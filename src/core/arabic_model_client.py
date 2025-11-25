"""
Arabic StableLM model client for CBT therapeutic responses
Uses Hugging Face transformers with stabilityai/ar-stablelm-2-chat
"""
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from typing import Dict, Optional, Any
import logging
import os
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)


class ArabicModelClient:
    """Client for Arabic StableLM model - specialized for Arabic CBT responses"""

    def __init__(self, model_name: str = 'stabilityai/ar-stablelm-2-chat'):
        self.model_name = model_name
        self.hf_token = os.getenv('HF_TOKEN')
        self.model = None
        self.tokenizer = None
        self.device = None
        self._initialized = False

    def initialize(self):
        """Initialize model and tokenizer (lazy loading)"""
        if self._initialized:
            return

        logger.info(f"Loading Arabic model: {self.model_name}")

        try:
            # Load tokenizer
            self.tokenizer = AutoTokenizer.from_pretrained(
                self.model_name,
                token=self.hf_token,
                trust_remote_code=True
            )

            # Load model with automatic device mapping
            self.model = AutoModelForCausalLM.from_pretrained(
                self.model_name,
                device_map="auto",
                torch_dtype=torch.float16,  # Use half precision for efficiency
                low_cpu_mem_usage=True,
                token=self.hf_token,
                trust_remote_code=True
            )

            self.device = self.model.device
            self._initialized = True

            logger.info(f"Model loaded successfully on device: {self.device}")

        except Exception as e:
            logger.error(f"Failed to load model: {e}")
            raise

    def generate_cbt_response(
        self,
        user_input: str,
        system_prompt: str,
        context: Optional[Dict] = None,
        max_tokens: int = 512,
        temperature: float = 0.7
    ) -> str:
        """
        Generate CBT therapeutic response

        Args:
            user_input: User's message or thought
            system_prompt: System prompt for CBT context
            context: Additional context
            max_tokens: Maximum tokens to generate
            temperature: Sampling temperature

        Returns:
            Generated response text
        """
        if not self._initialized:
            self.initialize()

        try:
            # Build conversation text manually
            conversation_text = f"{system_prompt}\n\nالمستخدم: {user_input}\n\nالمعالج:"

            # Tokenize
            inputs = self.tokenizer(
                conversation_text,
                return_tensors='pt',
                truncation=True,
                max_length=2048
            )

            # Move to device
            inputs = inputs.to(self.device)

            # Generate response using greedy decoding
            with torch.no_grad():
                outputs = self.model.generate(
                    inputs.input_ids,
                    attention_mask=inputs.attention_mask,
                    max_new_tokens=max_tokens,
                    do_sample=False,
                    repetition_penalty=1.1,
                    pad_token_id=self.tokenizer.eos_token_id,
                    eos_token_id=self.tokenizer.eos_token_id,
                    use_cache=True
                )

            # Decode only the generated tokens (exclude input)
            response = self.tokenizer.decode(
                outputs[0, inputs.input_ids.shape[-1]:],
                skip_special_tokens=True
            )

            return response.strip()

        except Exception as e:
            logger.error(f"Generation error: {e}")
            raise

    def generate_thought_challenge(
        self,
        thought: str,
        context: Optional[Dict] = None
    ) -> str:
        """Generate thought challenge response"""

        system_prompt = """أنت معالج متخصص في العلاج المعرفي السلوكي (CBT) للتعافي من إدمان المحتوى الجنسي.

مهمتك:
1. تحليل الفكرة التلقائية وتحديد التشويهات المعرفية
2. طرح أسئلة سقراطية لتحدي الفكرة
3. مساعدة المستخدم على صياغة فكرة بديلة متوازنة

المبادئ:
- غير حكمي تماماً
- متعاطف وداعم
- مركز على الأفكار والسلوكيات
- يستخدم تقنيات CBT المثبتة علمياً

الرد يجب أن يكون:
- موجز (3-5 جمل)
- عملي وقابل للتطبيق
- دافئ ومشجع"""

        user_message = f"الفكرة التلقائية: {thought}"

        if context:
            situation = context.get('situation', '')
            emotion = context.get('emotion', '')
            if situation:
                user_message = f"الموقف: {situation}\n{user_message}"
            if emotion:
                user_message += f"\nالمشاعر: {emotion}"

        return self.generate_cbt_response(user_message, system_prompt)

    def generate_crisis_intervention(
        self,
        urge_intensity: int,
        context: Optional[Dict] = None
    ) -> str:
        """Generate crisis intervention response"""

        system_prompt = """أنت معالج CBT متخصص في التدخل الفوري للأزمات.

المستخدم يواجه رغبة قوية الآن. مهمتك:
1. الاعتراف بصعوبة اللحظة
2. تذكير بأن الرغبات مؤقتة (تبلغ ذروتها في 15-20 دقيقة)
3. تقديم 3 إجراءات فورية: جسدية، ذهنية، بيئية
4. بث الأمل والثقة

النبرة: هادئة، توجيهية، داعمة
الطول: 3-4 جمل (الأزمة تتطلب إيجاز)"""

        trigger = context.get('trigger', 'غير محدد') if context else 'غير محدد'
        has_adhd = context.get('has_adhd', False) if context else False

        user_message = f"شدة الرغبة: {urge_intensity}/10\nالمحفز: {trigger}"

        if has_adhd:
            user_message += "\n(المستخدم لديه ADHD - يحتاج تركيز على السيطرة على الاندفاع)"

        return self.generate_cbt_response(user_message, system_prompt)

    def chat(
        self,
        message: str,
        conversation_history: Optional[list] = None,
        language: str = 'ar'
    ) -> str:
        """Generate conversational response for chatbot interface"""

        system_prompt = """أنت معالج متخصص في العلاج المعرفي السلوكي (CBT) للتعافي من إدمان المحتوى الجنسي.

مبادئ العمل:
- استخدم تقنيات CBT المثبتة علمياً
- كن غير حكمي تماماً ومتعاطف
- ركز على الأفكار والسلوكيات القابلة للتغيير
- قدم استراتيجيات عملية قابلة للتطبيق الفوري
- اسأل أسئلة سقراطية لتحفيز التفكير الذاتي

النبرة: محترفة، داعمة، واضحة
الأسلوب: مباشر، عملي، مبني على الأدلة"""

        if not self._initialized:
            self.initialize()

        try:
            logger.info(f"Chat called with message length: {len(message)}")

            # Build conversation text
            conversation_text = f"{system_prompt}\n\n"

            if conversation_history:
                for msg in conversation_history:
                    role = "المستخدم" if msg['role'] == 'user' else "المعالج"
                    conversation_text += f"{role}: {msg['content']}\n\n"

            conversation_text += f"المستخدم: {message}\n\nالمعالج:"

            logger.info(f"Conversation text length: {len(conversation_text)}")

            # Tokenize
            inputs = self.tokenizer(
                conversation_text,
                return_tensors='pt',
                truncation=True,
                max_length=2048
            )

            logger.info(f"Tokenizer output type: {type(inputs)}, has input_ids: {hasattr(inputs, 'input_ids')}")

            if inputs is None or not hasattr(inputs, 'input_ids'):
                raise ValueError(f"Tokenizer returned invalid output: {type(inputs)}")

            inputs = inputs.to(self.device)
            logger.info(f"Input IDs shape: {inputs.input_ids.shape}")

            # Generate response with minimal parameters
            logger.info("USING GREEDY DECODING - NEW CODE LOADED")
            with torch.no_grad():
                outputs = self.model.generate(
                    inputs.input_ids,
                    max_length=inputs.input_ids.shape[1] + 512,
                    num_beams=1,
                    do_sample=False
                )

            logger.info(f"Generated output shape: {outputs.shape}")

            response = self.tokenizer.decode(
                outputs[0, inputs.input_ids.shape[-1]:],
                skip_special_tokens=True
            )

            logger.info(f"Response decoded successfully, length: {len(response)}")
            return response.strip()

        except Exception as e:
            logger.error(f"Chat generation error: {e}", exc_info=True)
            raise

    def check_health(self) -> bool:
        """Check if model is loaded and accessible"""
        try:
            if not self._initialized:
                self.initialize()
            return True
        except Exception as e:
            logger.error(f"Health check failed: {e}")
            return False

    def unload_model(self):
        """Unload model from memory"""
        if self.model is not None:
            del self.model
            del self.tokenizer
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
            self.model = None
            self.tokenizer = None
            self._initialized = False
            logger.info("Model unloaded from memory")


# Example usage
if __name__ == "__main__":
    # Test the model
    client = ArabicModelClient()

    print("Testing Arabic StableLM model...")

    # Test thought challenge
    thought = "شفت واحدة على LinkedIn وجاتلي أفكار جنسية على طول"
    context = {
        'situation': 'تصفح LinkedIn',
        'emotion': 'إثارة'
    }

    print("\nTest 1: Thought Challenge")
    print(f"Input: {thought}")

    response = client.generate_thought_challenge(thought, context)
    print(f"Response: {response}")

    # Test crisis intervention
    print("\n\nTest 2: Crisis Intervention")
    print("Urge intensity: 8/10")

    crisis_response = client.generate_crisis_intervention(
        urge_intensity=8,
        context={'trigger': 'ضغط شغل', 'has_adhd': True}
    )
    print(f"Response: {crisis_response}")

    print("\n\nModel test complete!")
