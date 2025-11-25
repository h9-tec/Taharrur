import React, { useState } from 'react';
import { processThought } from '../services/api';
import type { EmotionType, ThoughtResponse } from '../types';

const EMOTIONS: { value: EmotionType; labelEn: string; labelAr: string }[] = [
  { value: 'anxiety', labelEn: 'Anxiety', labelAr: 'قلق' },
  { value: 'shame', labelEn: 'Shame', labelAr: 'عار' },
  { value: 'guilt', labelEn: 'Guilt', labelAr: 'ذنب' },
  { value: 'arousal', labelEn: 'Arousal', labelAr: 'إثارة' },
  { value: 'sadness', labelEn: 'Sadness', labelAr: 'حزن' },
  { value: 'anger', labelEn: 'Anger', labelAr: 'غضب' },
];

interface Props {
  language: 'ar' | 'en';
}

export const ThoughtRecorder: React.FC<Props> = ({ language }) => {
  const [situation, setSituation] = useState('');
  const [thought, setThought] = useState('');
  const [emotion, setEmotion] = useState<EmotionType>('anxiety');
  const [intensity, setIntensity] = useState(50);
  const [loading, setLoading] = useState(false);
  const [response, setResponse] = useState<ThoughtResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!situation.trim() || !thought.trim()) {
      setError(language === 'ar' ? 'الرجاء ملء جميع الحقول' : 'Please fill all fields');
      return;
    }

    setLoading(true);
    setError(null);
    setResponse(null);

    const result = await processThought({
      situation,
      thought,
      emotion,
      emotion_intensity: intensity,
    });

    setLoading(false);

    if (result.error) {
      setError(result.error);
    } else {
      setResponse(result.data!);
    }
  };

  const t = {
    title: language === 'ar' ? 'سجل فكرة تلقائية' : 'Automatic Thought Record',
    situation: language === 'ar' ? 'الموقف' : 'Situation',
    thought: language === 'ar' ? 'الفكرة التلقائية' : 'Automatic Thought',
    emotion: language === 'ar' ? 'المشاعر' : 'Emotion',
    intensity: language === 'ar' ? 'شدة المشاعر' : 'Emotion Intensity',
    submit: language === 'ar' ? 'تحليل الفكرة' : 'Analyze Thought',
    analyzing: language === 'ar' ? 'جاري التحليل...' : 'Analyzing...',
    aiResponse: language === 'ar' ? 'التحليل المعرفي السلوكي' : 'CBT Analysis',
    distortions: language === 'ar' ? 'التشويهات المعرفية المكتشفة' : 'Detected Cognitive Distortions',
    nextSteps: language === 'ar' ? 'الخطوات التالية' : 'Next Steps',
  };

  return (
    <div className="card">
      <div className="card-header">{t.title}</div>

      <form onSubmit={handleSubmit}>
        <div className="form-group">
          <label>{t.situation}</label>
          <textarea
            value={situation}
            onChange={(e) => setSituation(e.target.value)}
            placeholder={language === 'ar' ? 'مثال: شفت صورة على السوشيال ميديا' : 'e.g., Saw an image on social media'}
            disabled={loading}
          />
        </div>

        <div className="form-group">
          <label>{t.thought}</label>
          <textarea
            value={thought}
            onChange={(e) => setThought(e.target.value)}
            placeholder={language === 'ar' ? 'مثال: جاتلي أفكار جنسية' : 'e.g., Had intrusive sexual thoughts'}
            disabled={loading}
          />
        </div>

        <div className="form-group">
          <label>{t.emotion}</label>
          <select value={emotion} onChange={(e) => setEmotion(e.target.value as EmotionType)} disabled={loading}>
            {EMOTIONS.map((em) => (
              <option key={em.value} value={em.value}>
                {language === 'ar' ? em.labelAr : em.labelEn}
              </option>
            ))}
          </select>
        </div>

        <div className="slider-container">
          <label>{t.intensity}</label>
          <div className="slider-value">{intensity}/100</div>
          <input
            type="range"
            min="0"
            max="100"
            value={intensity}
            onChange={(e) => setIntensity(parseInt(e.target.value))}
            disabled={loading}
          />
        </div>

        <button type="submit" disabled={loading}>
          {loading ? t.analyzing : t.submit}
        </button>
      </form>

      {error && (
        <div className="alert alert-error" style={{ marginTop: '20px' }}>
          {error}
        </div>
      )}

      {loading && (
        <div className="loading">
          <div className="spinner"></div>
          <p>{t.analyzing}</p>
        </div>
      )}

      {response && (
        <div className="response-box">
          <h3>{t.aiResponse}</h3>
          <p>{response.response}</p>

          {response.analysis.detected_distortions.length > 0 && (
            <div className="distortions-list">
              <strong>{t.distortions}:</strong>
              {response.analysis.detected_distortions.map((dist, idx) => (
                <div key={idx} className="distortion-item">
                  <span>{dist.type}</span>
                  <span>{Math.round(dist.confidence * 100)}%</span>
                </div>
              ))}
            </div>
          )}

          {response.next_steps.length > 0 && (
            <div className="next-steps">
              <strong>{t.nextSteps}:</strong>
              <ul>
                {response.next_steps.map((step, idx) => (
                  <li key={idx}>{step}</li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}
    </div>
  );
};
