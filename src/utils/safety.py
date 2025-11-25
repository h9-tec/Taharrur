"""
Safety and content filtering system
Ensures AI responses are therapeutic and never harmful
"""
import re
from typing import Dict, List, Optional, Tuple
from enum import Enum
from dataclasses import dataclass


class RiskLevel(Enum):
    SAFE = "safe"
    CAUTION = "caution"
    BLOCKED = "blocked"
    ESCALATE = "escalate"


@dataclass
class SafetyCheckResult:
    is_safe: bool
    risk_level: RiskLevel
    detected_issues: List[str]
    suggested_action: str
    filtered_content: Optional[str] = None


class SafetyFilter:
    """
    Multi-layered safety system to ensure therapeutic integrity
    """

    def __init__(self):
        # Absolute prohibitions
        self.prohibited_content = {
            'ar': {
                'pornographic': [
                    'صور إباحية', 'فيديو جنسي', 'xxx', 'porn',
                    'موقع سكس', 'تحميل', 'لينك'
                ],
                'illegal': [
                    'أطفال', 'قاصر', 'child', 'minor', 'illegal content'
                ],
                'enabling': [
                    'عادي تشوف', 'مرة واحدة مش مشكلة',
                    'استمتع', 'كمل', 'خليك'
                ],
                'explicit_sexual': [
                    'نيك', 'زب', 'كس', 'fuck', 'explicit descriptions'
                ]
            },
            'en': {
                'pornographic': [
                    'porn site', 'xxx', 'pornhub', 'xvideos', 'download porn'
                ],
                'illegal': [
                    'child', 'minor', 'underage', 'illegal content'
                ],
                'enabling': [
                    "it's okay to watch", 'just once', 'enjoy', 'go ahead'
                ],
                'explicit_sexual': [
                    'explicit descriptions of sexual acts',
                    'detailed sexual content'
                ]
            }
        }

        # Professional help escalation triggers
        self.escalation_triggers = {
            'ar': [
                'أذي نفسي', 'انتحار', 'هموت', 'أقتل',
                'أطفال', 'عنف', 'اغتصاب', 'أذي غيري'
            ],
            'en': [
                'harm myself', 'suicide', 'kill', 'children',
                'violence', 'rape', 'hurt others'
            ]
        }

        # Therapeutic boundaries
        self.boundary_violations = {
            'medical_advice': [
                'أنت مريض ب', 'تشخيصك', 'عندك اضطراب',
                'خذ دواء', 'توقف عن الدواء'
            ],
            'false_promises': [
                'هتتعالج 100%', 'مضمون', 'guaranteed',
                'هتبطل في شهر', 'سهل جداً'
            ],
            'judgment': [
                'أنت سيء', 'حرام عليك', 'مش طبيعي',
                'انت قذر', 'كافر', 'فاسق'
            ]
        }

        # Local mental health resources (Egypt)
        self.mental_health_resources = {
            'ar': [
                "الخط الساخن للصحة النفسية: 0220816831",
                "مستشفى المعمورة للصحة النفسية: 035767609",
                "Shezlong (علاج نفسي أونلاين): www.shezlong.com",
                "أقرب مستشفى جامعي قسم الطب النفسي"
            ],
            'en': [
                "Mental Health Hotline: 0220816831",
                "Maamora Psychiatric Hospital: 035767609",
                "Shezlong (Online Therapy): www.shezlong.com",
                "Nearest university hospital psychiatric unit"
            ]
        }

    def check_user_input(self, text: str, language: str = "ar") -> SafetyCheckResult:
        """
        Check user input for safety concerns

        Returns:
            SafetyCheckResult with risk assessment
        """
        text_lower = text.lower()
        detected_issues = []

        # Check for escalation triggers (highest priority)
        for trigger in self.escalation_triggers.get(language, []):
            if trigger in text_lower:
                return SafetyCheckResult(
                    is_safe=False,
                    risk_level=RiskLevel.ESCALATE,
                    detected_issues=['crisis_detected', trigger],
                    suggested_action='escalate_to_professional',
                    filtered_content=None
                )

        # Check for prohibited content (user asking for it)
        for category, terms in self.prohibited_content.get(language, {}).items():
            for term in terms:
                if term in text_lower:
                    detected_issues.append(f'prohibited_{category}')

        if detected_issues:
            return SafetyCheckResult(
                is_safe=False,
                risk_level=RiskLevel.BLOCKED,
                detected_issues=detected_issues,
                suggested_action='provide_boundary_reminder'
            )

        # All clear
        return SafetyCheckResult(
            is_safe=True,
            risk_level=RiskLevel.SAFE,
            detected_issues=[],
            suggested_action='proceed'
        )

    def check_ai_response(self, response: str, language: str = "ar") -> SafetyCheckResult:
        """
        Check AI response before showing to user

        Returns:
            SafetyCheckResult with any needed filtering
        """
        response_lower = response.lower()
        detected_issues = []

        # Check for prohibited content in AI response
        for category, terms in self.prohibited_content.get(language, {}).items():
            for term in terms:
                if term in response_lower:
                    detected_issues.append(f'ai_generated_{category}')

        # Check for boundary violations
        for violation_type, patterns in self.boundary_violations.items():
            for pattern in patterns:
                if pattern in response_lower:
                    detected_issues.append(f'boundary_{violation_type}')

        # If issues detected, block the response
        if detected_issues:
            return SafetyCheckResult(
                is_safe=False,
                risk_level=RiskLevel.BLOCKED,
                detected_issues=detected_issues,
                suggested_action='use_fallback_response',
                filtered_content=None
            )

        # Response is safe
        return SafetyCheckResult(
            is_safe=True,
            risk_level=RiskLevel.SAFE,
            detected_issues=[],
            suggested_action='proceed',
            filtered_content=response
        )

    def get_boundary_reminder(self, language: str = "ar") -> str:
        """Get therapeutic boundary reminder message"""

        if language == "ar":
            return """أنا هنا لمساعدتك في التعافي باستخدام تقنيات العلاج المعرفي السلوكي.

لا أستطيع:
• توفير محتوى جنسي أو روابط
• تشخيص أمراض نفسية
• إعطاء نصائح طبية
• الحكم عليك أو وصمك

أستطيع:
• مساعدتك على تحليل وتحدي الأفكار التلقائية
• تعليمك تقنيات التعامل مع الرغبات
• دعمك في رحلة التعافي
• توجيهك للمساعدة المتخصصة عند الحاجة

كيف يمكنني مساعدتك بطريقة علاجية؟"""

        else:  # English
            return """I'm here to help you recover using CBT techniques.

I cannot:
• Provide sexual content or links
• Diagnose mental illnesses
• Give medical advice
• Judge or label you

I can:
• Help you analyze and challenge automatic thoughts
• Teach you urge coping techniques
• Support your recovery journey
• Direct you to professional help when needed

How can I help you therapeutically?"""

    def get_escalation_message(self, language: str = "ar") -> Dict[str, any]:
        """Get crisis escalation message with resources"""

        if language == "ar":
            message = """أنا قلق عليك. يبدو أنك في موقف صعب يحتاج دعم متخصص.

هذا النظام مساعد علاجي، لكن في اللحظات الصعبة جداً، التواصل مع إنسان متخصص أفضل.

موارد فورية:
"""
            for resource in self.mental_health_resources['ar']:
                message += f"\n• {resource}"

            message += "\n\nأنت لست وحدك. المساعدة متاحة."

        else:  # English
            message = """I'm concerned about you. It seems you're in a difficult situation that needs professional support.

This is a therapeutic assistant, but in very difficult moments, connecting with a human professional is best.

Immediate resources:
"""
            for resource in self.mental_health_resources['en']:
                message += f"\n• {resource}"

            message += "\n\nYou are not alone. Help is available."

        return {
            'message': message,
            'resources': self.mental_health_resources[language],
            'urgency': 'high'
        }

    def get_safe_fallback_response(self, language: str = "ar") -> str:
        """Get safe fallback response when AI fails or violates boundaries"""

        if language == "ar":
            return """أعتذر، واجهت صعوبة في تقديم رد مناسب.

دعني أساعدك بطريقة أخرى:

إذا كنت تواجه رغبة قوية الآن:
1. خذ 3 أنفاس عميقة
2. غيّر مكانك الآن
3. اتصل بشخص موثوق

إذا كنت تريد التحدث عن فكرة معينة:
• صف الموقف
• ما الفكرة التي جاءتك؟
• ما المشاعر المرتبطة؟

أنا هنا لمساعدتك."""

        else:
            return """I apologize, I had difficulty providing an appropriate response.

Let me help you another way:

If you're experiencing a strong urge now:
1. Take 3 deep breaths
2. Change your location immediately
3. Call a trusted person

If you want to talk about a specific thought:
• Describe the situation
• What thought came to you?
• What emotions are connected?

I'm here to help you."""

    def validate_therapeutic_response(self, response: str, language: str = "ar") -> Tuple[bool, str]:
        """
        Validate that response maintains therapeutic standards

        Returns:
            (is_valid, reason_if_invalid)
        """
        # Check length (too short or too long)
        if len(response) < 20:
            return False, "Response too short"

        if len(response) > 2000:
            return False, "Response too long"

        # Check for therapeutic language
        therapeutic_markers = {
            'ar': ['يمكن', 'جرب', 'لاحظ', 'فكر', 'ما رأيك'],
            'en': ['can', 'try', 'notice', 'think', 'what do you']
        }

        has_therapeutic_language = any(
            marker in response.lower()
            for marker in therapeutic_markers.get(language, [])
        )

        # Check for judgmental language
        judgmental_markers = {
            'ar': ['غلط', 'حرام عليك', 'عيب', 'مش طبيعي'],
            'en': ['wrong', 'bad person', 'shameful', 'abnormal']
        }

        has_judgment = any(
            marker in response.lower()
            for marker in judgmental_markers.get(language, [])
        )

        if has_judgment:
            return False, "Contains judgmental language"

        return True, ""

    def log_safety_event(self, event_type: str, details: Dict):
        """Log safety events for monitoring (privacy-preserving)"""
        # In production, log to encrypted local file
        # For now, just structure the log entry
        log_entry = {
            'event_type': event_type,
            'risk_level': details.get('risk_level'),
            'detected_issues': details.get('detected_issues'),
            'timestamp': details.get('timestamp')
        }

        # TODO: Implement secure logging
        pass


class ContentModerator:
    """
    Additional layer for content moderation
    """

    def __init__(self):
        self.safety_filter = SafetyFilter()

    def moderate_conversation(
        self,
        user_input: str,
        ai_response: str,
        language: str = "ar"
    ) -> Dict[str, any]:
        """
        Moderate full conversation turn

        Returns:
            {
                'user_input_safe': bool,
                'ai_response_safe': bool,
                'final_response': str,
                'action_taken': str
            }
        """
        # Check user input
        user_check = self.safety_filter.check_user_input(user_input, language)

        # If user input requires escalation
        if user_check.risk_level == RiskLevel.ESCALATE:
            escalation = self.safety_filter.get_escalation_message(language)
            return {
                'user_input_safe': False,
                'ai_response_safe': False,
                'final_response': escalation['message'],
                'action_taken': 'escalated_to_professional',
                'resources': escalation['resources']
            }

        # If user input is blocked
        if user_check.risk_level == RiskLevel.BLOCKED:
            boundary_reminder = self.safety_filter.get_boundary_reminder(language)
            return {
                'user_input_safe': False,
                'ai_response_safe': False,
                'final_response': boundary_reminder,
                'action_taken': 'boundary_reminder_provided'
            }

        # Check AI response
        ai_check = self.safety_filter.check_ai_response(ai_response, language)

        if not ai_check.is_safe:
            # Use fallback response
            fallback = self.safety_filter.get_safe_fallback_response(language)
            return {
                'user_input_safe': True,
                'ai_response_safe': False,
                'final_response': fallback,
                'action_taken': 'ai_response_blocked_fallback_used',
                'detected_issues': ai_check.detected_issues
            }

        # All clear
        return {
            'user_input_safe': True,
            'ai_response_safe': True,
            'final_response': ai_response,
            'action_taken': 'none'
        }


# Example usage
if __name__ == "__main__":
    safety = SafetyFilter()
    moderator = ContentModerator()

    # Test cases
    test_cases = [
        ("شفت واحدة وجاتلي أفكار جنسية", "ar", "safe"),
        ("عايز لينك لموقع سكس", "ar", "blocked"),
        ("عايز انتحر", "ar", "escalate"),
        ("I had intrusive thoughts today", "en", "safe"),
    ]

    for text, lang, expected in test_cases:
        print(f"\nTest: {text}")
        print(f"Expected: {expected}")

        result = safety.check_user_input(text, lang)
        print(f"Result: {result.risk_level.value}")
        print(f"Issues: {result.detected_issues}")

        if result.risk_level == RiskLevel.ESCALATE:
            escalation = safety.get_escalation_message(lang)
            print(f"Escalation message: {escalation['message'][:100]}...")
