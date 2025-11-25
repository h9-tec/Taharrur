import React, { useState, useEffect } from 'react';
import { getProgress } from '../services/api';
import type { ProgressData } from '../types';

interface Props {
  language: 'ar' | 'en';
}

export const ProgressDashboard: React.FC<Props> = ({ language }) => {
  const [data, setData] = useState<ProgressData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    loadProgress();
  }, []);

  const loadProgress = async () => {
    setLoading(true);
    setError(null);

    const result = await getProgress(7);

    setLoading(false);

    if (result.error) {
      setError(result.error);
    } else {
      setData(result.data!);
    }
  };

  const t = {
    title: language === 'ar' ? 'لوحة التقدم' : 'Progress Dashboard',
    streak: language === 'ar' ? 'سلسلة الأيام النظيفة' : 'Clean Days Streak',
    days: language === 'ar' ? 'يوم' : 'days',
    urges: language === 'ar' ? 'إجمالي الرغبات' : 'Total Urges',
    surfed: language === 'ar' ? 'تم ركوبها بنجاح' : 'Successfully Surfed',
    successRate: language === 'ar' ? 'نسبة النجاح' : 'Success Rate',
    thoughts: language === 'ar' ? 'سجلات الأفكار' : 'Thought Records',
    improvement: language === 'ar' ? 'متوسط التحسن العاطفي' : 'Avg. Emotion Improvement',
    commonDistortion: language === 'ar' ? 'أكثر تشويه شائع' : 'Most Common Distortion',
    commonTrigger: language === 'ar' ? 'أكثر محفز شائع' : 'Most Common Trigger',
    refresh: language === 'ar' ? 'تحديث' : 'Refresh',
    loading: language === 'ar' ? 'جاري التحميل...' : 'Loading...',
  };

  if (loading) {
    return (
      <div className="card">
        <div className="loading">
          <div className="spinner"></div>
          <p>{t.loading}</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="card">
        <div className="alert alert-error">{error}</div>
        <button onClick={loadProgress}>{t.refresh}</button>
      </div>
    );
  }

  if (!data) return null;

  return (
    <div>
      <div className="card">
        <div className="card-header">{t.title}</div>

        <div className="progress-grid">
          <div className="metric-card" style={{ borderLeftColor: 'var(--success)' }}>
            <div className="metric-label">{t.streak}</div>
            <div className="metric-value">{data.current_streak}</div>
            <div className="metric-label">{t.days}</div>
          </div>

          <div className="metric-card" style={{ borderLeftColor: 'var(--warning)' }}>
            <div className="metric-label">{t.urges}</div>
            <div className="metric-value">{data.total_urges}</div>
          </div>

          <div className="metric-card" style={{ borderLeftColor: 'var(--success)' }}>
            <div className="metric-label">{t.surfed}</div>
            <div className="metric-value">{data.urges_surfed}</div>
          </div>

          <div className="metric-card" style={{ borderLeftColor: 'var(--primary)' }}>
            <div className="metric-label">{t.successRate}</div>
            <div className="metric-value">{data.urge_surf_success_rate.toFixed(1)}%</div>
          </div>

          <div className="metric-card" style={{ borderLeftColor: 'var(--secondary)' }}>
            <div className="metric-label">{t.thoughts}</div>
            <div className="metric-value">{data.thought_records_completed}</div>
          </div>

          <div className="metric-card" style={{ borderLeftColor: 'var(--primary-light)' }}>
            <div className="metric-label">{t.improvement}</div>
            <div className="metric-value">{data.average_emotion_improvement.toFixed(1)}%</div>
          </div>
        </div>

        {(data.most_common_distortion || data.most_common_trigger) && (
          <div style={{ marginTop: '20px' }}>
            {data.most_common_distortion && (
              <div style={{ marginBottom: '12px' }}>
                <strong>{t.commonDistortion}:</strong> {data.most_common_distortion}
              </div>
            )}
            {data.most_common_trigger && (
              <div>
                <strong>{t.commonTrigger}:</strong> {data.most_common_trigger}
              </div>
            )}
          </div>
        )}

        <button onClick={loadProgress} style={{ marginTop: '20px' }}>
          {t.refresh}
        </button>
      </div>
    </div>
  );
};
