import React, { useState, useEffect } from 'react';
import { ChatInterface } from './components/ChatInterface';
import { Sidebar } from './components/Sidebar';
import { healthCheck } from './services/api';
import './styles/index.css';

const App: React.FC = () => {
  const [language, setLanguage] = useState<'ar' | 'en'>('ar');
  const [apiStatus, setApiStatus] = useState<'checking' | 'online' | 'offline'>('checking');

  useEffect(() => {
    checkApi();
    const interval = setInterval(checkApi, 30000); // Check every 30 seconds
    return () => clearInterval(interval);
  }, []);

  const checkApi = async () => {
    const result = await healthCheck();
    setApiStatus(result.data ? 'online' : 'offline');
  };

  const t = {
    topBarTitle: language === 'ar' ? 'دردشة اليوم' : 'Today\'s Chat',
    topBarSubtitle: language === 'ar'
      ? 'كل ما تكتبه هنا بينك وبين تحرر؛ ما فيش حكم ولا لوم.'
      : 'Everything you write here is between you and Taharrur; no judgment, no blame.',
    progressLabel: language === 'ar' ? 'التقدّم في خطة ٧ أيام' : 'Progress in 7-day plan',
    tags: language === 'ar'
      ? ['سرّي 100%', 'مناسب +18 فقط', 'دعم سلوكي وليس بديلًا عن العلاج الطبي']
      : ['100% Private', 'Ages 18+ only', 'Behavioral support, not a substitute for medical treatment'],
  };

  return (
    <div dir={language === 'ar' ? 'rtl' : 'ltr'} className="app-shell">
      <Sidebar apiStatus={apiStatus} />

      <main className="main-pane">
        <header className="top-bar">
          <div className="top-bar-info">
            <h1>{t.topBarTitle}</h1>
            <p>{t.topBarSubtitle}</p>
            <div className="tag-row">
              {t.tags.map((tag, index) => (
                <span key={index} className="tag">{tag}</span>
              ))}
            </div>
          </div>
          <div className="progress-wrapper">
            <span className="progress-label">{t.progressLabel}</span>
            <div className="progress-bar">
              <div className="progress-fill"></div>
            </div>
          </div>
        </header>

        <ChatInterface language={language} apiStatus={apiStatus} />
      </main>
    </div>
  );
};

export default App;
