"""
Core CBT Engine - Orchestrates cognitive restructuring and therapeutic interventions
"""
from typing import Dict, List, Optional, Tuple
from datetime import datetime

from src.core.ollama_client import OllamaCBTClient, InterventionType
from src.core.arabic_nlp import ArabicThoughtAnalyzer
from src.utils.safety import ContentModerator, SafetyFilter
from src.data.models import ThoughtRecord, UrgeLog, EmotionType, CognitiveDistortion
from src.data.database import TaharrurDatabase

try:
    from src.core.arabic_model_client import ArabicModelClient
    ARABIC_MODEL_AVAILABLE = True
except Exception as e:
    print(f"Arabic model not available: {e}")
    ARABIC_MODEL_AVAILABLE = False


class CBTEngine:
    """
    Main CBT therapeutic engine
    Coordinates thought analysis, AI responses, and safety checks
    """

    def __init__(
        self,
        db: TaharrurDatabase,
        ollama_client: Optional[OllamaCBTClient] = None,
        arabic_analyzer: Optional[ArabicThoughtAnalyzer] = None,
        use_arabic_model: bool = True
    ):
        self.db = db
        self.ollama = ollama_client or OllamaCBTClient()
        self.arabic_analyzer = arabic_analyzer or ArabicThoughtAnalyzer()
        self.moderator = ContentModerator()
        self.safety = SafetyFilter()

        # Initialize Arabic model if available and requested
        self.arabic_model = None
        self.use_arabic_model = use_arabic_model and ARABIC_MODEL_AVAILABLE

        if self.use_arabic_model:
            try:
                print("Initializing Arabic StableLM model...")
                self.arabic_model = ArabicModelClient()
                self.arabic_model.initialize()
                print("Arabic model ready!")
            except Exception as e:
                print(f"Failed to load Arabic model, falling back to Ollama: {e}")
                self.use_arabic_model = False

    def process_automatic_thought(
        self,
        user_id: str,
        situation: str,
        thought: str,
        emotion: str,
        emotion_intensity: int,
        urge_intensity: Optional[int] = None
    ) -> Dict[str, any]:
        """
        Process an automatic thought through full CBT workflow

        Steps:
        1. Analyze thought (NLP + distortion detection)
        2. Safety check
        3. Generate CBT challenge via AI
        4. Safety check AI response
        5. Save thought record
        6. Return structured response

        Args:
            user_id: User identifier
            situation: Triggering situation
            thought: Automatic thought
            emotion: Primary emotion
            emotion_intensity: 0-100 scale
            urge_intensity: Optional 1-10 scale

        Returns:
            Complete therapeutic response with analysis and suggestions
        """
        # Step 1: Analyze thought
        analysis = self.arabic_analyzer.analyze_thought(thought, urge_intensity)

        language = analysis['language']

        # Step 2: Safety check user input
        safety_check = self.safety.check_user_input(thought, language)

        # Handle escalation scenarios
        if safety_check.risk_level.value == 'escalate':
            escalation = self.safety.get_escalation_message(language)
            self._log_safety_alert(user_id, thought, safety_check)
            return {
                'success': False,
                'escalated': True,
                'message': escalation['message'],
                'resources': escalation['resources']
            }

        # Handle blocked content
        if safety_check.risk_level.value == 'blocked':
            boundary_msg = self.safety.get_boundary_reminder(language)
            return {
                'success': False,
                'blocked': True,
                'message': boundary_msg
            }

        # Step 3: Generate CBT challenge
        if self.use_arabic_model and language == 'ar':
            # Use Arabic-specialized model
            try:
                response_text = self.arabic_model.generate_thought_challenge(
                    thought=thought,
                    context={
                        'situation': situation,
                        'emotion': emotion,
                        'emotion_intensity': emotion_intensity,
                        'detected_distortions': [d['type'] for d in analysis['cognitive_distortions']],
                        'urgency_level': analysis['urgency_level']
                    }
                )
                ai_response = {
                    'success': True,
                    'response': response_text,
                    'intervention_type': 'thought_challenge',
                    'language': language
                }
            except Exception as e:
                print(f"Arabic model failed, using Ollama: {e}")
                ai_response = self.ollama.generate_response(
                    user_input=thought,
                    intervention_type=InterventionType.THOUGHT_CHALLENGE,
                    language=language,
                    context={
                        'situation': situation,
                        'emotion': emotion,
                        'emotion_intensity': emotion_intensity,
                        'detected_distortions': [d['type'] for d in analysis['cognitive_distortions']],
                        'urgency_level': analysis['urgency_level']
                    }
                )
        else:
            # Use Ollama
            ai_response = self.ollama.generate_response(
                user_input=thought,
                intervention_type=InterventionType.THOUGHT_CHALLENGE,
                language=language,
                context={
                    'situation': situation,
                    'emotion': emotion,
                    'emotion_intensity': emotion_intensity,
                    'detected_distortions': [d['type'] for d in analysis['cognitive_distortions']],
                    'urgency_level': analysis['urgency_level']
                }
            )

        # Step 4: Safety check AI response
        if ai_response['success']:
            moderation = self.moderator.moderate_conversation(
                user_input=thought,
                ai_response=ai_response['response'],
                language=language
            )

            final_response = moderation['final_response']
        else:
            # Ollama failed, use fallback
            final_response = self.safety.get_safe_fallback_response(language)

        # Step 5: Save thought record
        thought_record = ThoughtRecord(
            user_id=user_id,
            situation=situation,
            automatic_thought=thought,
            emotion=emotion,
            emotion_intensity=emotion_intensity,
            cognitive_distortions=[
                d['type'] for d in analysis['cognitive_distortions']
            ],
            language=language,
            ai_analysis=analysis
        )

        self.db.save_thought_record(thought_record)

        # Step 6: Return structured response
        return {
            'success': True,
            'response': final_response,
            'analysis': {
                'detected_distortions': analysis['cognitive_distortions'],
                'emotions_detected': analysis['emotions'],
                'urgency_level': analysis['urgency_level'],
                'language': language
            },
            'thought_record_id': thought_record.record_id,
            'next_steps': self._get_next_steps(analysis, language)
        }

    def handle_urge(
        self,
        user_id: str,
        urge_intensity: int,
        trigger_type: str,
        trigger_description: Optional[str] = None
    ) -> Dict[str, any]:
        """
        Handle real-time urge with immediate intervention

        Args:
            user_id: User identifier
            urge_intensity: 1-10 scale
            trigger_type: Type of trigger
            trigger_description: Optional description

        Returns:
            Immediate intervention response
        """
        # Get user context
        user = self.db.get_user(user_id)
        language = user.language_preference if user else 'ar'

        # Determine urgency
        is_crisis = urge_intensity >= 8

        # Get recent successful strategies
        recent_urges = self.db.get_recent_urges(user_id, hours=24)
        successful_strategies = [
            urge.coping_strategy
            for urge in recent_urges
            if urge.outcome == 'surfed' and urge.coping_strategy
        ]

        # Generate intervention
        if self.use_arabic_model and language == 'ar':
            # Use Arabic-specialized model for crisis intervention
            try:
                response_text = self.arabic_model.generate_crisis_intervention(
                    urge_intensity=urge_intensity,
                    context={
                        'trigger': trigger_type,
                        'trigger_description': trigger_description,
                        'time_of_day': datetime.now().strftime("%H:%M"),
                        'has_adhd': user.has_adhd if user else False,
                        'successful_strategies': successful_strategies[:3]
                    }
                )
                ai_response = {
                    'success': True,
                    'response': response_text,
                    'intervention_type': 'crisis_intervention' if is_crisis else 'urge_surfing',
                    'language': language
                }
            except Exception as e:
                print(f"Arabic model failed, using Ollama: {e}")
                if is_crisis:
                    ai_response = self.ollama.generate_response(
                        user_input=f"High urge: {urge_intensity}/10, Trigger: {trigger_description or trigger_type}",
                        intervention_type=InterventionType.CRISIS_INTERVENTION,
                        language=language,
                        context={
                            'urge_intensity': urge_intensity,
                            'trigger': trigger_type,
                            'time_of_day': datetime.now().strftime("%H:%M"),
                            'has_adhd': user.has_adhd if user else False,
                            'successful_strategies': successful_strategies[:3]
                        }
                    )
                else:
                    ai_response = self.ollama.generate_response(
                        user_input="",
                        intervention_type=InterventionType.URGE_SURFING,
                        language=language
                    )
        else:
            # Use Ollama
            if is_crisis:
                ai_response = self.ollama.generate_response(
                    user_input=f"High urge: {urge_intensity}/10, Trigger: {trigger_description or trigger_type}",
                    intervention_type=InterventionType.CRISIS_INTERVENTION,
                    language=language,
                    context={
                        'urge_intensity': urge_intensity,
                        'trigger': trigger_type,
                        'time_of_day': datetime.now().strftime("%H:%M"),
                        'has_adhd': user.has_adhd if user else False,
                        'successful_strategies': successful_strategies[:3]
                    }
                )
            else:
                ai_response = self.ollama.generate_response(
                    user_input="",
                    intervention_type=InterventionType.URGE_SURFING,
                    language=language
                )

        # Safety check
        if ai_response['success']:
            moderation = self.moderator.moderate_conversation(
                user_input=f"Urge: {urge_intensity}/10",
                ai_response=ai_response['response'],
                language=language
            )
            final_response = moderation['final_response']
        else:
            final_response = self._get_urge_fallback(urge_intensity, language)

        # Save urge log
        urge_log = UrgeLog(
            user_id=user_id,
            urge_intensity=urge_intensity,
            trigger_type=trigger_type,
            trigger_description=trigger_description
        )
        self.db.save_urge_log(urge_log)

        return {
            'success': True,
            'response': final_response,
            'is_crisis': is_crisis,
            'urge_log_id': urge_log.log_id,
            'suggested_actions': self._get_immediate_actions(urge_intensity, language),
            'timer_duration': 20  # minutes for urge surfing
        }

    def complete_thought_restructuring(
        self,
        thought_record_id: str,
        alternative_thought: str,
        outcome_emotion_intensity: int
    ) -> Dict[str, any]:
        """
        Complete a thought record with alternative thought

        Args:
            thought_record_id: ID of the thought record
            alternative_thought: Balanced alternative thought
            outcome_emotion_intensity: New emotion intensity after restructuring

        Returns:
            Success status and progress metrics
        """
        # Get thought record
        thought_records = self.db.get_thought_records(
            user_id="",  # Will be filtered by record_id
            limit=1000
        )

        thought_record = next(
            (tr for tr in thought_records if tr.record_id == thought_record_id),
            None
        )

        if not thought_record:
            return {
                'success': False,
                'error': 'Thought record not found'
            }

        # Update with alternative thought
        thought_record.alternative_thought = alternative_thought
        thought_record.outcome_emotion_intensity = outcome_emotion_intensity

        # Save updated record
        self.db.save_thought_record(thought_record)

        # Calculate improvement
        improvement = thought_record.emotion_intensity - outcome_emotion_intensity

        language = thought_record.language

        return {
            'success': True,
            'improvement': improvement,
            'improvement_percentage': (improvement / thought_record.emotion_intensity) * 100 if thought_record.emotion_intensity > 0 else 0,
            'encouragement': self._get_encouragement(improvement, language)
        }

    def _get_next_steps(self, analysis: Dict, language: str) -> List[str]:
        """Generate next steps based on analysis"""

        if language == "ar":
            steps = []

            if analysis['urgency_level'] == 'high':
                steps.append("خذ نفس عميق الآن")
                steps.append("غيّر مكانك أو نشاطك")

            if analysis['cognitive_distortions']:
                steps.append("جرب كتابة فكرة بديلة متوازنة")

            steps.append("راجع قيمك وأهدافك في التعافي")

            return steps

        else:  # English
            steps = []

            if analysis['urgency_level'] == 'high':
                steps.append("Take a deep breath now")
                steps.append("Change your location or activity")

            if analysis['cognitive_distortions']:
                steps.append("Try writing a balanced alternative thought")

            steps.append("Review your values and recovery goals")

            return steps

    def _get_immediate_actions(self, urge_intensity: int, language: str) -> List[Dict]:
        """Get immediate action suggestions for urges"""

        if language == "ar":
            actions = [
                {
                    'category': 'physical',
                    'action': 'دش بارد أو غسل الوجه بماء بارد',
                    'duration': '2 دقيقة'
                },
                {
                    'category': 'mental',
                    'action': 'تمرين التنفس 4-7-8',
                    'duration': '3 دقائق'
                },
                {
                    'category': 'environmental',
                    'action': 'اخرج من الغرفة، اتصل بصديق',
                    'duration': '5 دقائق'
                }
            ]

            if urge_intensity >= 8:
                actions.insert(0, {
                    'category': 'urgent',
                    'action': 'حرك جسمك: تمارين ضغط، مشي سريع',
                    'duration': '5 دقائق'
                })

        else:  # English
            actions = [
                {
                    'category': 'physical',
                    'action': 'Cold shower or splash cold water on face',
                    'duration': '2 minutes'
                },
                {
                    'category': 'mental',
                    'action': '4-7-8 breathing exercise',
                    'duration': '3 minutes'
                },
                {
                    'category': 'environmental',
                    'action': 'Leave the room, call a friend',
                    'duration': '5 minutes'
                }
            ]

            if urge_intensity >= 8:
                actions.insert(0, {
                    'category': 'urgent',
                    'action': 'Physical activity: push-ups, brisk walk',
                    'duration': '5 minutes'
                })

        return actions

    def _get_urge_fallback(self, urge_intensity: int, language: str) -> str:
        """Fallback urge response when AI unavailable"""

        if language == "ar":
            return f"""الرغبة عند {urge_intensity}/10. هذا صعب، لكن مؤقت.

افعل هذا الآن:
1. تنفس: 4 ثوانِ شهيق، 7 حبس، 8 زفير
2. حرك جسمك: قف، تمدد، امشِ
3. غيّر البيئة: اخرج من المكان

الرغبة ستنخفض في 15-20 دقيقة.
أنت أقوى منها."""

        else:
            return f"""Urge at {urge_intensity}/10. This is hard, but temporary.

Do this now:
1. Breathe: 4 sec in, 7 hold, 8 out
2. Move your body: stand, stretch, walk
3. Change environment: leave the space

Urge will decrease in 15-20 minutes.
You are stronger than it."""

    def _get_encouragement(self, improvement: int, language: str) -> str:
        """Get encouragement based on improvement"""

        if language == "ar":
            if improvement > 30:
                return "تحسن ممتاز! العمل على الأفكار فعلاً بيفرق 👏"
            elif improvement > 10:
                return "خطوة جيدة! تحدي الأفكار بيساعد"
            else:
                return "أحياناً التحسن صغير، وده طبيعي. استمر"
        else:
            if improvement > 30:
                return "Excellent improvement! Thought work really makes a difference 👏"
            elif improvement > 10:
                return "Good step! Challenging thoughts helps"
            else:
                return "Sometimes improvement is small, and that's normal. Keep going"

    def _log_safety_alert(self, user_id: str, user_text: str, safety_check):
        """Log safety alert to database"""
        from src.data.models import SafetyAlert

        alert = SafetyAlert(
            user_id=user_id,
            alert_type=safety_check.risk_level.value,
            user_text=user_text,
            detected_keywords=safety_check.detected_issues,
            escalation_recommended=safety_check.risk_level.value == 'escalate',
            resources_provided=self.safety.mental_health_resources['ar']
        )

        self.db.save_safety_alert(alert)

    def get_user_progress(self, user_id: str, days: int = 7) -> Dict[str, any]:
        """Get user progress summary"""

        # Get metrics
        metrics = self.db.get_daily_metrics(user_id, days)

        # Get recent thought records
        thought_records = self.db.get_thought_records(user_id, limit=days * 3)

        # Get recent urges
        recent_urges = self.db.get_recent_urges(user_id, hours=days * 24)

        # Calculate progress
        total_urges = len(recent_urges)
        surfed_urges = len([u for u in recent_urges if u.outcome == 'surfed'])
        success_rate = (surfed_urges / total_urges * 100) if total_urges > 0 else 0

        # Average emotion improvement
        completed_thoughts = [
            tr for tr in thought_records
            if tr.outcome_emotion_intensity is not None
        ]

        avg_improvement = 0
        if completed_thoughts:
            improvements = [
                tr.emotion_intensity - tr.outcome_emotion_intensity
                for tr in completed_thoughts
            ]
            avg_improvement = sum(improvements) / len(improvements)

        # Current streak
        current_streak = self.db.get_streak(user_id)

        return {
            'current_streak': current_streak,
            'total_urges': total_urges,
            'urges_surfed': surfed_urges,
            'urge_surf_success_rate': success_rate,
            'thought_records_completed': len(thought_records),
            'average_emotion_improvement': avg_improvement,
            'most_common_distortion': self._get_most_common_distortion(thought_records),
            'most_common_trigger': self._get_most_common_trigger(recent_urges)
        }

    def _get_most_common_distortion(self, thought_records: List[ThoughtRecord]) -> Optional[str]:
        """Get most common cognitive distortion"""
        from collections import Counter

        all_distortions = []
        for tr in thought_records:
            all_distortions.extend(tr.cognitive_distortions)

        if not all_distortions:
            return None

        return Counter(all_distortions).most_common(1)[0][0]

    def _get_most_common_trigger(self, urges: List[UrgeLog]) -> Optional[str]:
        """Get most common trigger type"""
        from collections import Counter

        triggers = [u.trigger_type for u in urges if u.trigger_type]

        if not triggers:
            return None

        return Counter(triggers).most_common(1)[0][0]
