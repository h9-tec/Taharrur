import React, { useState } from 'react';
import { handleUrge } from '../services/api';
import type { TriggerType, UrgeResponse } from '../types';

const TRIGGERS: { value: TriggerType; labelEn: string; labelAr: string }[] = [
  { value: 'stress', labelEn: 'Stress', labelAr: 'ضغط نفسي' },
  { value: 'boredom', labelEn: 'Boredom', labelAr: 'ملل' },
  { value: 'loneliness', labelEn: 'Loneliness', labelAr: 'وحدة' },
  { value: 'social_media', labelEn: 'Social Media', labelAr: 'سوشيال ميديا' },
  { value: 'visual', labelEn: 'Visual Trigger', labelAr: 'محفز بصري' },
  { value: 'sleep_deprivation', labelEn: 'Sleep Deprivation', labelAr: 'قلة نوم' },
  { value: 'other', labelEn: 'Other', labelAr: 'أخرى' },
];

interface Props {
  language: 'ar' | 'en';
}

export const UrgeTracker: React.FC<Props> = ({ language }) => {
  const [intensity, setIntensity] = useState(5);
  const [trigger, setTrigger] = useState<TriggerType>('stress');
  const [description, setDescription] = useState('');
  const [loading, setLoading] = useState(false);
  const [response, setResponse] = useState<UrgeResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    setLoading(true);
    setError(null);
    setResponse(null);

    const result = await handleUrge({
      urge_intensity: intensity,
      trigger_type: trigger,
      trigger_description: description || undefined,
    });

    setLoading(false);

    if (result.error) {
      setError(result.error);
    } else {
      setResponse(result.data!);
    }
  };

  const getIntensityColor = () => {
    if (intensity >= 8) return 'var(--error)';
    if (intensity >= 6) return 'var(--warning)';
    return 'var(--success)';
  };

  const t = {
    title: language === 'ar' ? 'التعامل مع الرغبة' : 'Urge Management',
    intensity: language === 'ar' ? 'شدة الرغبة' : 'Urge Intensity',
    trigger: language === 'ar' ? 'المحفز' : 'Trigger',
    description: language === 'ar' ? 'وصف (اختياري)' : 'Description (optional)',
    submit: language === 'ar' ? 'احصل على دعم فوري' : 'Get Immediate Support',
    processing: language === 'ar' ? 'جاري المعالجة...' : 'Processing...',
    crisis: language === 'ar' ? 'وضع الأزمة - تدخل فوري' : 'Crisis Mode - Immediate Intervention',
    intervention: language === 'ar' ? 'تدخل فوري' : 'Immediate Intervention',
    actions: language === 'ar' ? 'الإجراءات الموصى بها' : 'Recommended Actions',
    duration: language === 'ar' ? 'المدة' : 'Duration',
  };

  return (
    <div className="card">
      <div className="card-header">{t.title}</div>

      <form onSubmit={handleSubmit}>
        <div className="slider-container">
          <label>{t.intensity}</label>
          <div className="slider-value" style={{ color: getIntensityColor() }}>
            {intensity}/10
          </div>
          <input
            type="range"
            min="1"
            max="10"
            value={intensity}
            onChange={(e) => setIntensity(parseInt(e.target.value))}
            disabled={loading}
            style={{ accentColor: getIntensityColor() }}
          />
          {intensity >= 8 && (
            <div className="alert alert-warning">
              {language === 'ar'
                ? 'رغبة قوية جداً - سنوفر دعماً فورياً'
                : 'Very high intensity - immediate support will be provided'}
            </div>
          )}
        </div>

        <div className="form-group">
          <label>{t.trigger}</label>
          <select value={trigger} onChange={(e) => setTrigger(e.target.value as TriggerType)} disabled={loading}>
            {TRIGGERS.map((tr) => (
              <option key={tr.value} value={tr.value}>
                {language === 'ar' ? tr.labelAr : tr.labelEn}
              </option>
            ))}
          </select>
        </div>

        <div className="form-group">
          <label>{t.description}</label>
          <textarea
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            placeholder={language === 'ar' ? 'مثال: شفت صور على Instagram' : 'e.g., Saw images on Instagram'}
            disabled={loading}
            rows={3}
          />
        </div>

        <button type="submit" disabled={loading} className={intensity >= 8 ? 'error' : 'warning'}>
          {loading ? t.processing : t.submit}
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
          <p>{t.processing}</p>
        </div>
      )}

      {response && (
        <div className="response-box">
          <h3>{response.is_crisis ? t.crisis : t.intervention}</h3>
          <p>{response.response}</p>

          <div className="action-list">
            <strong>{t.actions}:</strong>
            {response.suggested_actions.map((action, idx) => (
              <div key={idx} className="action-item">
                <div className="action-category">{action.category.toUpperCase()}</div>
                <div>{action.action}</div>
                <div className="action-duration">
                  {t.duration}: {action.duration}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};
