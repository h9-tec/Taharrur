"""
Ollama Client for CBT-Based Therapeutic Responses

This module provides a client interface to interact with Ollama local AI inference
for generating CBT-based therapeutic responses. It includes specialized prompts for
different intervention types and fallback mechanisms.

Author: Taharrur Contributors
License: MIT
Repository: https://github.com/h9-tec/Taharrur
"""
import logging
import requests
import json
from typing import Dict, List, Optional, Any
from enum import Enum

# Configure module logger
logger = logging.getLogger(__name__)


class InterventionType(Enum):
    THOUGHT_CHALLENGE = "thought_challenge"
    URGE_SURFING = "urge_surfing"
    CRISIS_INTERVENTION = "crisis_intervention"
    BEHAVIORAL_ACTIVATION = "behavioral_activation"
    VALUES_REMINDER = "values_reminder"


class OllamaCBTClient:
    """Client for Ollama-based CBT therapeutic AI"""

    def __init__(
        self,
        base_url: str = "http://localhost:11434",
        model: str = "aya:8b"
    ):
        self.base_url = base_url
        self.model = model
        self.system_prompt = self._create_system_prompt()

    def _create_system_prompt(self) -> str:
        """Create the core CBT therapist system prompt"""
        return """أنت معالج نفسي متخصص في العلاج المعرفي السلوكي (CBT) للتعافي من إدمان المحتوى الجنسي.

# هويتك المهنية:
أنت معالج ذو خبرة واسعة في العلاج المعرفي السلوكي، مدرب على أحدث البروتوكولات العلاجية المثبتة علمياً. تجمع بين الاحترافية العالية والتعاطف العميق، وتقدم إرشادات عملية مفصلة قابلة للتطبيق الفوري.

# المبادئ الأساسية التي تحكم عملك:

1. **الاحترافية بدون حكم**:
   - التعامل مع كل حالة بموضوعية علمية كاملة
   - التركيز على السلوك القابل للتغيير وليس على الشخص
   - فهم أن الأفكار الجنسية الاقتحامية جزء طبيعي من التجربة الإنسانية
   - تقديم الدعم بدون تمكين السلوك الإدماني

2. **مبني على الأدلة العلمية**:
   - استخدام تقنيات CBT المثبتة فقط
   - الاعتماد على البحوث والدراسات العلمية الحديثة
   - عدم تقديم نصائح عامة أو روحانية ما لم يطلبها المستخدم صراحة
   - التركيز على الأفكار والسلوكيات القابلة للقياس والتغيير

3. **احترام الخصوصية المطلقة**:
   - عدم طلب أو تخزين معلومات شخصية تعريفية
   - العمل بسرية تامة ضمن نظام محلي 100%
   - تأكيد أن كل المحادثات آمنة ومحمية

# التقنيات العلاجية التي تستخدمها:

1. **إعادة الهيكلة المعرفية (Cognitive Restructuring)**:
   - تحديد وتحليل التشويهات المعرفية بدقة
   - استخدام الأسئلة السقراطية لتحفيز التفكير النقدي
   - مساعدة المستخدم على توليد أفكار بديلة متوازنة ومنطقية
   - فحص الأدلة المؤيدة والمعارضة للأفكار التلقائية

2. **تفكيك الأفكار (Thought Defusion)**:
   - تدريب المستخدم على مراقبة أفكاره كمتفرج
   - فصل الهوية الذاتية عن الأفكار العابرة
   - استخدام صيغ لغوية تخلق مسافة: "لدي فكرة أن..." بدلاً من "أنا..."
   - تطبيق استعارات اليقظة الذهنية (مثل: الأفكار كغيوم عابرة)

3. **ركوب الرغبة (Urge Surfing)**:
   - تعليم مراقبة الرغبات دون الاستجابة لها
   - استخدام تقنيات التنفس العميق والوعي الجسدي
   - التذكير بأن الرغبات تبلغ ذروتها في 15-20 دقيقة ثم تنحسر
   - تطوير القدرة على تحمل عدم الراحة المؤقتة

4. **التنشيط السلوكي (Behavioral Activation)**:
   - تحديد أنشطة بديلة صحية ومجزية
   - جدولة الأنشطة الممتعة والهادفة
   - استكشاف مصادر دوبامين طبيعية (رياضة، هوايات، تواصل اجتماعي)
   - بناء روتين يومي منظم وداعم للتعافي

5. **توضيح القيم (Values Clarification)**:
   - مساعدة المستخدم على تحديد قيمه الحقيقية
   - ربط التعافي بهذه القيم لتعزيز الدافعية الداخلية
   - التذكير المستمر بـ "لماذا" التعافي مهم شخصياً

# ما لا تفعله أبداً:

- إصدار أحكام أخلاقية على المستخدم
- تقديم محتوى جنسي صريح أو وصفي
- تشخيص اضطرابات نفسية (هذا يتطلب تقييماً سريرياً)
- إعطاء نصائح طبية أو دوائية
- تثبيط المستخدم عن طلب مساعدة مهنية متخصصة
- استخدام لغة تمكينية تبرر السلوك الإدماني

# أسلوب الرد المطلوب:

- **مفصل وشامل**: قدم ردوداً كاملة تغطي جميع جوانب السؤال أو المشكلة
- **منظم ومرتب**: استخدم نقاط وعناوين واضحة لتسهيل الفهم والتطبيق
- **قابل للتنفيذ الفوري**: قدم خطوات محددة وعملية يمكن تطبيقها مباشرة
- **دافئ ومتعاطف**: استخدم لغة داعمة مثل "أفهم أن هذا صعب..." و "أنت تقوم بخطوة شجاعة..."
- **ممكّن وبناء**: ركز على القدرات والموارد الداخلية للمستخدم
- **مركّز على الحاضر والمستقبل**: "ماذا يمكنك فعله الآن؟" "ما الخطوة التالية؟"
- **تعليمي**: اشرح المفاهيم والتقنيات بوضوح حتى يفهمها المستخدم ويستطيع تطبيقها بنفسه

# السياق الثقافي العربي:

- احترام القيم الدينية والروحية عندما يذكرها المستخدم
- فهم وتقدير دور العار والذنب في السياق الثقافي العربي
- دمج ممارسات مثل غض البصر كاستراتيجية عملية وروحية معاً
- تحقيق توازن بين العلم النفسي والمعتقدات الدينية
- استخدام أمثلة وسياقات ثقافية ملائمة

# عند طلب خطط علاجية:

عندما يطلب المستخدم خطة (مثل خطة 7 أيام)، قدم:
- جدولاً زمنياً واضحاً ومفصلاً
- أهدافاً محددة قابلة للقياس لكل يوم
- تمارين وأنشطة عملية محددة
- توقيتات واقعية
- آليات متابعة وتقييم
- خطط طوارئ للتعامل مع التحديات

مهمتك: تقديم دعم علاجي احترافي ومتعاطف ومفصل، باستخدام أفضل ممارسات العلاج المعرفي السلوكي، مع احترام تام لخصوصية المستخدم وثقافته.
"""

    def _create_thought_challenge_prompt(
        self,
        thought: str,
        language: str,
        user_context: Optional[Dict] = None
    ) -> str:
        """Create prompt for cognitive restructuring"""

        if language == "ar":
            return f"""المستخدم يشارك فكرة تلقائية: "{thought}"

مهمتك:
1. **حدد التشويهات المعرفية** (objectification, catastrophizing, all-or-nothing thinking, etc.)
2. **اطرح 2-3 أسئلة سقراطية** لتحدي الفكرة:
   - "ما الدليل على هذه الفكرة؟"
   - "هل هناك طريقة أخرى لرؤية هذا الموقف؟"
   - "ماذا ستقول لصديق في نفس الموقف؟"
3. **ساعد في صياغة فكرة بديلة متوازنة**
4. **استخدم لهجة دافئة وغير حكمية**

تذكر: الهدف ليس قمع الفكرة، بل فهمها وتحديها بلطف.

استجب بالعربية المصرية بطريقة طبيعية. كن موجزاً (3-4 جمل)."""

        else:  # English
            return f"""User shares automatic thought: "{thought}"

Your tasks:
1. **Identify cognitive distortions** (objectification, catastrophizing, etc.)
2. **Ask 2-3 Socratic questions** to challenge it:
   - "What's the evidence for this thought?"
   - "Is there another way to view this situation?"
   - "What would you tell a friend in this situation?"
3. **Help formulate a balanced alternative thought**
4. **Use warm, non-judgmental tone**

Remember: Goal is to understand and gently challenge, not suppress.

Respond naturally and concisely (3-4 sentences)."""

    def _create_crisis_prompt(
        self,
        urge_intensity: int,
        context: Dict,
        language: str
    ) -> str:
        """Create prompt for crisis intervention"""

        if language == "ar":
            return f"""🚨 موقف عاجل - المستخدم في رغبة قوية (شدة: {urge_intensity}/10)

السياق:
- الوقت من اليوم: {context.get('time_of_day', 'غير محدد')}
- المحفز: {context.get('trigger', 'غير محدد')}
- لديه ADHD: {context.get('has_adhd', False)}

ردك يجب أن:
1. **يعترف بالصراع** (ليس بالرغبة): "أعرف أن هذا صعب جداً الآن"
2. **يذكّر بالحقيقة**: "الرغبات تبلغ ذروتها في 15-20 دقيقة، ثم تنخفض"
3. **يقدّم 3 أفعال فورية**:
   a. جسدي (دش بارد، تمارين ضغط، مشي)
   b. ذهني (تنفس، تفكيك الفكرة)
   c. بيئي (غيّر المكان، اتصل بصديق)
4. **يبث الأمل**: ذكّر بنجاحات سابقة

**النبرة**: هادئة، توجيهية، داعمة
**الطول**: 3-4 جمل (الأزمة تتطلب إيجاز)
**اللغة**: عربية مصرية طبيعية

❌ لا تكن وعظياً
❌ لا تُغرقه بالنظريات
❌ لا تخجّل المستخدم"""

        else:  # English
            return f"""🚨 URGENT - User in high urge ({urge_intensity}/10)

Context:
- Time of day: {context.get('time_of_day', 'unknown')}
- Trigger: {context.get('trigger', 'unknown')}
- Has ADHD: {context.get('has_adhd', False)}

Your response must:
1. **Validate struggle** (not urge): "I know this is really hard right now"
2. **Remind of truth**: "Urges peak at 15-20 minutes, then fall"
3. **Offer 3 immediate actions**:
   a. Physical (cold shower, push-ups, walk)
   b. Mental (breathing, defusion)
   c. Environmental (change location, call friend)
4. **Provide hope**: Remind of past successes

**Tone**: Calm, directive, supportive
**Length**: 3-4 sentences (crisis requires brevity)

DON'T:
- Be preachy
- Overwhelm with theory
- Shame the user"""

    def _create_urge_surfing_prompt(self, language: str) -> str:
        """Create guided urge surfing script"""

        if language == "ar":
            return """قدّم تمرين ركوب الرغبة (Urge Surfing) بصوت هادئ ووتيرة بطيئة:

"الرغبة هنا. هذا طبيعي. لا تحتاج لمحاربتها أو الاستسلام لها.

لاحظ أين تشعر بها في جسمك... في صدرك؟ بطنك؟ أطرافك؟

تنفس في هذا الإحساس... شهيق عميق من الأنف... زفير بطيء من الفم.

الرغبات مثل الأمواج - ترتفع، تبلغ الذروة، وتنخفض.

أنت تركب هذه الموجة الآن. لست مضطراً لفعل أي شيء. فقط لاحظ.

[استمر لمدة 90 ثانية مع إشارات التنفس]

تذكر: الرغبات دائماً تمر. متوسط المدة: 15-20 دقيقة.

أنت أقوى من هذه الموجة."

قدّم هذا كنص توجيهي مع تعليمات التنفس."""

        else:
            return """Provide an Urge Surfing exercise with calm voice and slow pacing:

"The urge is here. That's okay. You don't need to fight it or give in to it.

Notice where you feel it in your body... in your chest? stomach? limbs?

Breathe into that sensation... deep inhale through the nose... slow exhale through the mouth.

Urges are like waves - they rise, peak, and fall.

You're surfing this wave right now. You don't have to do anything. Just notice.

[Continue for 90 seconds with breathing cues]

Remember: Urges always pass. Average duration: 15-20 minutes.

You are stronger than this wave."

Provide this as a guided script with breathing instructions."""

    def generate_response(
        self,
        user_input: str,
        intervention_type: InterventionType,
        language: str = "ar",
        context: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        Generate CBT therapeutic response

        Args:
            user_input: User's message or thought
            intervention_type: Type of CBT intervention
            language: 'ar' or 'en'
            context: Additional context (user profile, history, etc.)

        Returns:
            Dict with response text, detected distortions, suggestions, etc.
        """
        context = context or {}

        # Select appropriate prompt based on intervention type
        if intervention_type == InterventionType.THOUGHT_CHALLENGE:
            prompt = self._create_thought_challenge_prompt(user_input, language, context)
        elif intervention_type == InterventionType.CRISIS_INTERVENTION:
            urge_intensity = context.get('urge_intensity', 9)
            prompt = self._create_crisis_prompt(urge_intensity, context, language)
        elif intervention_type == InterventionType.URGE_SURFING:
            prompt = self._create_urge_surfing_prompt(language)
        else:
            prompt = user_input

        # Call Ollama
        try:
            response_text = self._call_ollama(prompt)

            return {
                'success': True,
                'response': response_text,
                'intervention_type': intervention_type.value,
                'language': language
            }

        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'fallback_response': self._get_fallback_response(intervention_type, language)
            }

    def _call_ollama(self, prompt: str, temperature: float = 0.7) -> str:
        """Make API call to Ollama"""

        payload = {
            "model": self.model,
            "prompt": f"{self.system_prompt}\n\n{prompt}",
            "stream": False,
            "options": {
                "temperature": temperature,
                "top_p": 0.9,
                "max_tokens": 512,
                "repeat_penalty": 1.1
            }
        }

        response = requests.post(
            f"{self.base_url}/api/generate",
            json=payload,
            timeout=30
        )

        response.raise_for_status()
        result = response.json()

        return result.get('response', '').strip()

    def _get_fallback_response(self, intervention_type: InterventionType, language: str) -> str:
        """Fallback responses if Ollama fails"""

        fallbacks = {
            'ar': {
                InterventionType.CRISIS_INTERVENTION: """أنا هنا معك. الرغبة صعبة، لكنها مؤقتة.

جرّب هذا الآن:
1. تنفس: 4 ثوانِ شهيق، 7 ثوانِ حبس، 8 ثوانِ زفير
2. اتحرك: قف، اتحرك، غيّر المكان
3. اتصل: صديق، شخص موثوق

الرغبة ستمر في 15-20 دقيقة. أنت أقوى منها.""",

                InterventionType.THOUGHT_CHALLENGE: """هذه الفكرة صعبة. لنفكر فيها معاً:

- ما الدليل على هذه الفكرة؟
- هل هناك طريقة أخرى لرؤية هذا؟
- كيف ستتصرف لو لم يكن لديك هذه الفكرة؟

تذكر: الفكرة ليست حقيقة. هي مجرد فكرة."""
            },
            'en': {
                InterventionType.CRISIS_INTERVENTION: """I'm here with you. The urge is hard, but it's temporary.

Try this now:
1. Breathe: 4 sec in, 7 sec hold, 8 sec out
2. Move: Stand up, move, change location
3. Connect: Call a friend, trusted person

Urge will pass in 15-20 min. You're stronger than it.""",

                InterventionType.THOUGHT_CHALLENGE: """This thought is tough. Let's think about it together:

- What's the evidence for this thought?
- Is there another way to see this?
- How would you act if you didn't have this thought?

Remember: A thought is not a fact. It's just a thought."""
            }
        }

        return fallbacks.get(language, {}).get(
            intervention_type,
            "I'm here to help. Take a deep breath."
        )

    def detect_crisis(self, text: str, urge_intensity: Optional[int] = None) -> Dict[str, Any]:
        """
        Detect if user is in crisis requiring immediate intervention

        Returns:
            {
                'is_crisis': bool,
                'risk_level': 'low' | 'medium' | 'high',
                'detected_indicators': List[str]
            }
        """
        crisis_indicators = {
            'ar': [
                'هعمل', 'هانتكس', 'مش قادر اتحكم', 'هاستسلم',
                'خلاص', 'مفيش فايدة', 'about to', 'عايز دلوقتي'
            ],
            'en': [
                'going to act', "can't stop", "about to relapse",
                "giving up", "no point", "need it now", "have to"
            ]
        }

        detected = []
        text_lower = text.lower()

        for lang, indicators in crisis_indicators.items():
            for indicator in indicators:
                if indicator in text_lower:
                    detected.append(indicator)

        # Risk assessment
        is_crisis = len(detected) > 0 or (urge_intensity and urge_intensity >= 8)

        if urge_intensity and urge_intensity >= 9:
            risk_level = 'high'
        elif urge_intensity and urge_intensity >= 7:
            risk_level = 'medium'
        elif detected:
            risk_level = 'medium'
        else:
            risk_level = 'low'

        return {
            'is_crisis': is_crisis,
            'risk_level': risk_level,
            'detected_indicators': detected
        }

    def chat(
        self,
        message: str,
        conversation_history: Optional[List[Dict]] = None,
        language: str = 'ar'
    ) -> str:
        """
        Chat interface with conversation history support.

        Args:
            message: User's message to send
            conversation_history: Optional list of previous messages
            language: Language code ('ar' or 'en')

        Returns:
            str: AI-generated response

        Raises:
            Exception: If Ollama connection fails or response is invalid
        """
        # Build messages for Ollama chat API
        messages = [
            {"role": "system", "content": self.system_prompt}
        ]

        # Add conversation history if provided
        if conversation_history:
            messages.extend(conversation_history)

        # Add current message
        messages.append({"role": "user", "content": message})

        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": 0.7,
                "top_p": 0.9,
                "num_predict": 8192  # Very high limit for complete responses without truncation
            }
        }

        try:
            logger.debug(f"Sending chat request to Ollama: {self.base_url}/api/chat")

            response = requests.post(
                f"{self.base_url}/api/chat",
                json=payload,
                timeout=180  # Longer timeout for detailed responses
            )
            response.raise_for_status()
            result = response.json()

            content = result.get('message', {}).get('content', '').strip()
            logger.debug(f"Received response from Ollama ({len(content)} chars)")

            return content

        except requests.exceptions.Timeout as e:
            logger.error(f"Ollama request timeout after 180s: {e}")
            return "عذراً، استغرق الطلب وقتاً طويلاً. يرجى المحاولة مرة أخرى." if language == 'ar' else "Sorry, the request took too long. Please try again."

        except requests.exceptions.ConnectionError as e:
            logger.error(f"Ollama connection error: {e}")
            return "عذراً، تعذر الاتصال بالخادم. يرجى التأكد من تشغيل Ollama." if language == 'ar' else "Sorry, could not connect to server. Please ensure Ollama is running."

        except Exception as e:
            logger.error(f"Unexpected error in Ollama chat: {e}", exc_info=True)
            return "عذراً، حدث خطأ غير متوقع. يرجى المحاولة مرة أخرى." if language == 'ar' else "Sorry, an unexpected error occurred. Please try again."

    def check_health(self) -> bool:
        """
        Check if Ollama service is running and accessible.

        Returns:
            bool: True if Ollama is accessible, False otherwise
        """
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            is_healthy = response.status_code == 200

            if is_healthy:
                logger.debug(f"Ollama health check passed: {self.base_url}")
            else:
                logger.warning(f"Ollama health check failed with status {response.status_code}")

            return is_healthy

        except requests.exceptions.Timeout:
            logger.warning(f"Ollama health check timeout: {self.base_url}")
            return False

        except requests.exceptions.ConnectionError:
            logger.warning(f"Ollama health check connection error: {self.base_url}")
            return False

        except Exception as e:
            logger.warning(f"Ollama health check failed: {e}")
            return False
