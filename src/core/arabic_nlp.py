"""
Arabic NLP analyzer for thought pattern detection and cognitive distortion identification
"""
import re
from typing import List, Dict, Optional, Tuple
from enum import Enum


class SentimentLevel(Enum):
    VERY_NEGATIVE = "very_negative"
    NEGATIVE = "negative"
    NEUTRAL = "neutral"
    POSITIVE = "positive"
    VERY_POSITIVE = "very_positive"


class ArabicThoughtAnalyzer:
    """
    Analyze Arabic thought patterns for cognitive distortions and emotional content
    """

    def __init__(self):
        # Cognitive distortion patterns (Arabic + Egyptian dialect)
        self.distortion_patterns = {
            'objectification': {
                'keywords': [
                    'جسم', 'جسمها', 'شكل', 'شكلها', 'مثيرة', 'sexy',
                    'قوام', 'منحنيات', 'صدر', 'مؤخرة'
                ],
                'patterns': [
                    r'بس\s+جسم',  # "just a body"
                    r'شكلها\s+حلو',
                    r'مثيرة\s+جداً'
                ]
            },

            'catastrophizing': {
                'keywords': [
                    'مستحيل', 'مش قادر', 'أبداً', 'never', 'خلاص',
                    'ميئوس', 'مفيش فايدة', 'انتهيت'
                ],
                'patterns': [
                    r'مش\s+قادر\s+(أتحكم|أبطل|أتوقف)',
                    r'مستحيل\s+أ\w+',
                    r'خلاص\s+(ضايع|انتهيت)',
                    r'مفيش\s+فايدة'
                ]
            },

            'all_or_nothing': {
                'keywords': [
                    'كله', 'كل', 'دايماً', 'أبداً', 'always', 'never',
                    'طول الوقت', 'مرة واحدة'
                ],
                'patterns': [
                    r'كل\s+(مرة|يوم|لحظة)',
                    r'دايماً\s+بـ?\w+',
                    r'(طاهر|فاسد)',  # pure or corrupt
                    r'(نجحت|فشلت)',  # succeeded or failed (no middle ground)
                ]
            },

            'mind_reading': {
                'keywords': [
                    'عايزة', 'قصدها', 'تقصد', 'واضح إنها',
                    'أكيد هي', 'تستاهل', 'طالبة الانتباه'
                ],
                'patterns': [
                    r'أكيد\s+(هي|هو)\s+\w+',
                    r'واضح\s+إن(ها|ه)\s+\w+',
                    r'قصد(ها|ه)\s+\w+'
                ]
            },

            'emotional_reasoning': {
                'keywords': [
                    'حاسس', 'شاعر', 'feeling', 'مشاعري',
                    'إحساسي', 'عاطفتي'
                ],
                'patterns': [
                    r'حاسس\s+ب\w+\s+يبقى',  # "feeling X so it must be..."
                    r'لأني\s+\w+\s+يبقى',
                    r'مشاعري\s+بتقول'
                ]
            },

            'should_statements': {
                'keywords': [
                    'لازم', 'المفروض', 'يجب', 'must', 'should',
                    'ضروري', 'عيب', 'حرام'
                ],
                'patterns': [
                    r'(لازم|المفروض|يجب)\s+أ\w+',
                    r'عيب\s+(عليا|علي)',
                    r'ضروري\s+\w+'
                ]
            },

            'labeling': {
                'keywords': [
                    'أنا فاشل', 'أنا ضعيف', 'أنا مريض',
                    'أنا مدمن', 'أنا قذر', 'أنا سيء'
                ],
                'patterns': [
                    r'أنا\s+(فاشل|ضعيف|مريض|مدمن|قذر|سيء)',
                    r'(بقيت|بقيت|أصبحت)\s+\w+'
                ]
            }
        }

        # Emotion keywords (Arabic + Egyptian)
        self.emotion_keywords = {
            'shame': ['عار', 'خزي', 'فضيحة', 'عيب', 'مش normal'],
            'guilt': ['ذنب', 'ندم', 'تأنيب', 'حرام', 'معصية'],
            'anxiety': ['قلق', 'خوف', 'توتر', 'رعب', 'قلقان', 'خايف'],
            'arousal': ['إثارة', 'شهوة', 'رغبة', 'شبق', 'عايز', 'محتاج'],
            'sadness': ['حزن', 'زعل', 'اكتئاب', 'يأس', 'حزين', 'زعلان'],
            'anger': ['غضب', 'زعل', 'عصبية', 'غيظ', 'عصبي', 'متضايق'],
            'hope': ['أمل', 'تفاؤل', 'ثقة', 'متفائل', 'هحاول'],
            'peace': ['سلام', 'هدوء', 'طمأنينة', 'راحة', 'مرتاح']
        }

        # Urgency indicators
        self.urgency_keywords = {
            'high': ['دلوقتي', 'الآن', 'حالاً', 'هلحق', 'مش قادر استنى', 'هموت'],
            'medium': ['قريب', 'عن شوية', 'قوية', 'صعبة'],
            'low': ['شوية', 'خفيفة', 'عابرة', 'بسيطة']
        }

        # Sexual content indicators (for safety filtering)
        self.sexual_content_keywords = [
            'نيك', 'جنس', 'سكس', 'porn', 'xxx', 'أفلام إباحية',
            'ممارسة', 'استمناء', 'عادة سرية'
        ]

    def normalize_arabic(self, text: str) -> str:
        """Normalize Arabic text (remove diacritics, normalize alef, etc.)"""
        # Remove diacritics
        arabic_diacritics = re.compile("""
            ّ    | # Tashdid
            َ    | # Fatha
            ً    | # Tanwin Fath
            ُ    | # Damma
            ٌ    | # Tanwin Damm
            ِ    | # Kasra
            ٍ    | # Tanwin Kasr
            ْ    | # Sukun
            ـ     # Tatwil/Kashida
        """, re.VERBOSE)

        text = re.sub(arabic_diacritics, '', text)

        # Normalize alef
        text = re.sub("[إأآا]", "ا", text)

        # Normalize teh marbuta
        text = re.sub("ة", "ه", text)

        # Normalize yeh
        text = re.sub("ى", "ي", text)

        return text

    def detect_cognitive_distortions(self, text: str) -> List[Dict[str, any]]:
        """
        Detect cognitive distortions in Arabic text

        Returns:
            List of detected distortions with confidence scores
        """
        text_normalized = self.normalize_arabic(text.lower())
        detected = []

        for distortion_type, patterns in self.distortion_patterns.items():
            score = 0
            matched_terms = []

            # Check keywords
            for keyword in patterns['keywords']:
                keyword_normalized = self.normalize_arabic(keyword.lower())
                if keyword_normalized in text_normalized:
                    score += 1
                    matched_terms.append(keyword)

            # Check regex patterns
            for pattern in patterns['patterns']:
                if re.search(pattern, text_normalized):
                    score += 2  # Patterns are stronger indicators
                    matched_terms.append(f"pattern:{pattern}")

            if score > 0:
                detected.append({
                    'type': distortion_type,
                    'confidence': min(score / 3, 1.0),  # Normalize to 0-1
                    'matched_terms': matched_terms
                })

        # Sort by confidence
        detected.sort(key=lambda x: x['confidence'], reverse=True)

        return detected

    def detect_emotions(self, text: str) -> Dict[str, float]:
        """
        Detect emotions in text with intensity scores

        Returns:
            Dict of emotion: intensity (0-1)
        """
        text_normalized = self.normalize_arabic(text.lower())
        emotions = {}

        for emotion, keywords in self.emotion_keywords.items():
            score = 0
            for keyword in keywords:
                keyword_normalized = self.normalize_arabic(keyword.lower())
                # Count occurrences
                count = len(re.findall(r'\b' + re.escape(keyword_normalized) + r'\b', text_normalized))
                score += count

            if score > 0:
                emotions[emotion] = min(score / 2, 1.0)  # Normalize

        return emotions

    def calculate_urgency(self, text: str, urge_intensity: Optional[int] = None) -> Tuple[str, float]:
        """
        Calculate urgency level based on text and optional urge intensity

        Returns:
            (urgency_level: 'low'|'medium'|'high', confidence: 0-1)
        """
        text_normalized = self.normalize_arabic(text.lower())

        # Score based on keywords
        urgency_scores = {'high': 0, 'medium': 0, 'low': 0}

        for level, keywords in self.urgency_keywords.items():
            for keyword in keywords:
                keyword_normalized = self.normalize_arabic(keyword.lower())
                if keyword_normalized in text_normalized:
                    urgency_scores[level] += 1

        # Consider urge intensity if provided
        if urge_intensity:
            if urge_intensity >= 8:
                urgency_scores['high'] += 3
            elif urge_intensity >= 6:
                urgency_scores['medium'] += 2
            else:
                urgency_scores['low'] += 1

        # Determine level
        max_score = max(urgency_scores.values())
        if max_score == 0:
            return ('low', 0.3)

        urgency_level = max(urgency_scores, key=urgency_scores.get)
        confidence = min(max_score / 4, 1.0)

        return (urgency_level, confidence)

    def detect_language(self, text: str) -> str:
        """Detect if text is primarily Arabic or English"""
        # Simple heuristic: check for Arabic characters
        arabic_chars = len(re.findall(r'[\u0600-\u06FF]', text))
        total_chars = len(re.findall(r'\w', text))

        if total_chars == 0:
            return 'en'

        arabic_ratio = arabic_chars / total_chars

        return 'ar' if arabic_ratio > 0.3 else 'en'

    def analyze_thought(
        self,
        text: str,
        urge_intensity: Optional[int] = None
    ) -> Dict[str, any]:
        """
        Comprehensive thought analysis

        Returns:
            Complete analysis including distortions, emotions, urgency, etc.
        """
        language = self.detect_language(text)

        analysis = {
            'language': language,
            'original_text': text,
            'normalized_text': self.normalize_arabic(text) if language == 'ar' else text,
            'cognitive_distortions': self.detect_cognitive_distortions(text),
            'emotions': self.detect_emotions(text),
            'urgency_level': None,
            'urgency_confidence': 0.0,
            'contains_sexual_content': self._contains_sexual_content(text),
            'word_count': len(text.split()),
            'character_count': len(text)
        }

        # Calculate urgency
        urgency_level, urgency_confidence = self.calculate_urgency(text, urge_intensity)
        analysis['urgency_level'] = urgency_level
        analysis['urgency_confidence'] = urgency_confidence

        return analysis

    def _contains_sexual_content(self, text: str) -> bool:
        """Check if text contains explicit sexual content (for safety filtering)"""
        text_normalized = self.normalize_arabic(text.lower())

        for keyword in self.sexual_content_keywords:
            keyword_normalized = self.normalize_arabic(keyword.lower())
            if keyword_normalized in text_normalized:
                return True

        return False

    def generate_summary(self, analysis: Dict) -> str:
        """Generate human-readable summary of analysis (in Arabic)"""
        distortions = analysis['cognitive_distortions']
        emotions = analysis['emotions']
        urgency = analysis['urgency_level']

        summary_parts = []

        # Distortions
        if distortions:
            top_distortions = [d['type'] for d in distortions[:2]]
            distortion_names_ar = {
                'objectification': 'تشييء',
                'catastrophizing': 'تهويل',
                'all_or_nothing': 'تفكير أبيض أو أسود',
                'mind_reading': 'قراءة الأفكار',
                'emotional_reasoning': 'استنتاج عاطفي',
                'should_statements': 'عبارات الالزام',
                'labeling': 'وصم الذات'
            }
            distortions_ar = [distortion_names_ar.get(d, d) for d in top_distortions]
            summary_parts.append(f"تشويهات معرفية مكتشفة: {', '.join(distortions_ar)}")

        # Emotions
        if emotions:
            top_emotion = max(emotions, key=emotions.get)
            emotion_names_ar = {
                'shame': 'عار',
                'guilt': 'ذنب',
                'anxiety': 'قلق',
                'arousal': 'إثارة',
                'sadness': 'حزن',
                'anger': 'غضب',
                'hope': 'أمل',
                'peace': 'سلام'
            }
            emotion_ar = emotion_names_ar.get(top_emotion, top_emotion)
            summary_parts.append(f"المشاعر السائدة: {emotion_ar}")

        # Urgency
        urgency_names_ar = {
            'high': 'عالية',
            'medium': 'متوسطة',
            'low': 'منخفضة'
        }
        urgency_ar = urgency_names_ar.get(urgency, urgency)
        summary_parts.append(f"مستوى الإلحاح: {urgency_ar}")

        return " | ".join(summary_parts)


# Example usage and testing
if __name__ == "__main__":
    analyzer = ArabicThoughtAnalyzer()

    # Test cases
    test_thoughts = [
        "شفت واحدة على LinkedIn وجاتلي أفكار جنسية على طول",
        "أنا مش قادر أتحكم في نفسي خالص، مستحيل أبطل",
        "حاسس برغبة قوية دلوقتي ومش عارف أعمل إيه",
        "I saw someone attractive and had intrusive thoughts"
    ]

    for thought in test_thoughts:
        print(f"\n{'='*60}")
        print(f"Thought: {thought}")
        print(f"{'='*60}")

        analysis = analyzer.analyze_thought(thought, urge_intensity=7)

        print(f"Language: {analysis['language']}")
        print(f"Urgency: {analysis['urgency_level']} (confidence: {analysis['urgency_confidence']:.2f})")

        if analysis['cognitive_distortions']:
            print("\nCognitive Distortions:")
            for dist in analysis['cognitive_distortions']:
                print(f"  - {dist['type']}: {dist['confidence']:.2f}")

        if analysis['emotions']:
            print("\nEmotions:")
            for emotion, intensity in analysis['emotions'].items():
                print(f"  - {emotion}: {intensity:.2f}")

        print(f"\nSummary: {analyzer.generate_summary(analysis)}")
