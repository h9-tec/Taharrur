import React from 'react';

interface SidebarProps {
  apiStatus: 'checking' | 'online' | 'offline';
}

export const Sidebar: React.FC<SidebarProps> = ({ apiStatus }) => {
  const getStatusText = () => {
    if (apiStatus === 'checking') return 'جاري الاتصال...';
    if (apiStatus === 'online') return 'يدعم العربية (بالكامل – لا يتم حفظ هويتك الشخصية)';
    return 'غير متصل بالخادم';
  };

  return (
    <aside className="sidebar">
      <div>
        <div className="brand">
          <div className="brand-logo">تح</div>
          <div>
            <div className="brand-txt-main">Taharrur | تحرر</div>
            <div className="brand-txt-sub">مساعد تعافٍ سري من الاستخدام القهري للمحتوى الإباحي</div>
          </div>
        </div>

        <div className="pill">
          <span className={`pill-dot ${apiStatus === 'offline' ? 'offline' : ''}`}></span>
          <span>{getStatusText()}</span>
        </div>
      </div>

      <section className="sidebar-section">
        <h3>ملخص اليوم</h3>
        <p>أنت الآن في اليوم <strong>٧</strong> من خطتك الحالية.</p>
        <div className="metrics-row">
          <div className="metric-pill">
            <div className="metric-label">آخر انتكاسة</div>
            <div className="metric-value">منذ ٣ أيام</div>
          </div>
          <div className="metric-pill">
            <div className="metric-label">التزام اليوم</div>
            <div className="metric-value">2/3 عادات</div>
          </div>
        </div>
      </section>

      <section className="sidebar-section">
        <h3>أهدافك الحالية</h3>
        <ul className="goals-list">
          <li>تقليل استخدام المحتوى الإباحي إلى 0 دقيقة/اليوم.</li>
          <li>روتين قبل النوم بدون شاشة ٤ أيام في الأسبوع.</li>
          <li>تسجيل المشاعر قبل أي انزلاق محتمل.</li>
        </ul>
        <button type="button" className="btn-outline-light">تعديل الأهداف</button>
      </section>

      <section className="sidebar-section">
        <h3>تذكير اليوم</h3>
        <p>الانتكاسة معلومة نتعلم منها، مش حكم نهائي عليك.</p>
      </section>

      <div className="sidebar-spacer"></div>

      <footer className="sidebar-footer">
        <span className="privacy">
          <span className="icon-lock">🔒</span>
          100% محلي – لا يُحفظ شيء أونلاين
        </span>
        <span>بناءً على العلاج المعرفي السلوكي (CBT)</span>
      </footer>
    </aside>
  );
};
