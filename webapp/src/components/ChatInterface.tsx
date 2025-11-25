import React, { useState, useRef, useEffect } from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';

interface Message {
  role: 'user' | 'assistant';
  content: string;
  timestamp: Date;
}

interface Props {
  language: 'ar' | 'en';
  apiStatus: 'checking' | 'online' | 'offline';
}

const quickReplies = [
  'أول مرة أحاول أبطّل',
  'وقعت بعد فترة انقطاع طويلة',
  'مش متأكد إذا اللي عندي اسمه إدمان ولا لأ',
  'عايز خطة ٧ أيام واضحة ألتزم بيها'
];

const translations = {
  ar: {
    chatTitle: 'تحرر · جلسة صباحية',
    chatSubtitle: 'ابدأ اليوم بخطوة صغيرة واعية بدل تصفح عشوائي.',
    placeholder: 'اكتب اللي حاسس بيه الآن…',
    send: 'إرسال',
    newChat: 'محادثة جديدة',
    thinking: 'جاري التفكير...',
    error: 'حدث خطأ في الاتصال. تأكد من تشغيل الخادم وحاول مرة أخرى.',
    statusConnecting: 'جاري الاتصال...',
    statusOnline: 'متصل الآن · يستجيب في ثوانٍ',
    statusOffline: 'غير متصل',
    welcomeMessage: 'أهلًا بك في تحرر.\nهنا المساحة اللي تقدر تحكي فيها عن استخدامك للمحتوى الإباحي بدون ما حد يحكم عليك أو يفضحك.',
    welcomeQuestion: 'قبل ما نبدأ: إيه أقرب وصف لوضعك حاليًا؟',
    systemNote: 'تذكير لطيف: التفاصيل الصريحة مش لازمة. اللي يهمنا هو الموقف والمشاعر قبل وأثناء وبعد.',
    inputHint: 'تحرر لا يستبدل الطبيب أو المعالج المتخصص؛ هو خطوة مساعدة لتنظيم السلوك والفهم.',
  },
  en: {
    chatTitle: 'Taharrur · Morning Session',
    chatSubtitle: 'Start the day with a small mindful step instead of random browsing.',
    placeholder: 'Type what you feel now…',
    send: 'Send',
    newChat: 'New Chat',
    thinking: 'Thinking...',
    error: 'Connection error. Make sure the server is running and try again.',
    statusConnecting: 'Connecting...',
    statusOnline: 'Online now · Responds in seconds',
    statusOffline: 'Offline',
    welcomeMessage: 'Welcome to Taharrur.\nThis is a space where you can talk about your pornography use without judgment or exposure.',
    welcomeQuestion: 'Before we start: What best describes your current situation?',
    systemNote: 'Gentle reminder: Explicit details are not necessary. What matters is the situation and feelings before, during, and after.',
    inputHint: 'Taharrur does not replace a doctor or specialized therapist; it is an assistive step to organize behavior and understanding.',
  },
};

export const ChatInterface: React.FC<Props> = ({ language, apiStatus }) => {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [showQuickReplies, setShowQuickReplies] = useState(true);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const chatLogRef = useRef<HTMLDivElement>(null);
  const shouldAutoScrollRef = useRef(true);

  const t = translations[language];

  // Load messages from localStorage on mount
  useEffect(() => {
    const savedMessages = localStorage.getItem('taharrur_messages');
    if (savedMessages) {
      try {
        const parsed = JSON.parse(savedMessages);
        // Convert timestamp strings back to Date objects
        const messagesWithDates = parsed.map((msg: any) => ({
          ...msg,
          timestamp: new Date(msg.timestamp),
        }));
        setMessages(messagesWithDates);
        setShowQuickReplies(messagesWithDates.length === 0);
      } catch (err) {
        console.error('Failed to load messages from localStorage:', err);
      }
    }
  }, []);

  // Save messages to localStorage whenever they change
  useEffect(() => {
    if (messages.length > 0) {
      localStorage.setItem('taharrur_messages', JSON.stringify(messages));
    }
  }, [messages]);

  const scrollToBottom = () => {
    if (shouldAutoScrollRef.current) {
      messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
    }
  };

  // Check if user is at bottom of chat
  const isUserAtBottom = () => {
    if (!chatLogRef.current) return true;
    const { scrollTop, scrollHeight, clientHeight } = chatLogRef.current;
    return scrollHeight - scrollTop - clientHeight < 50; // 50px threshold
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, isLoading]);

  // Detect manual scrolling
  useEffect(() => {
    const chatLog = chatLogRef.current;
    if (!chatLog) return;

    const handleScroll = () => {
      shouldAutoScrollRef.current = isUserAtBottom();
    };

    chatLog.addEventListener('scroll', handleScroll);
    return () => chatLog.removeEventListener('scroll', handleScroll);
  }, []);

  const sendMessage = async (messageText?: string) => {
    const textToSend = messageText || input.trim();
    if (!textToSend || isLoading) return;

    const userMessage: Message = {
      role: 'user',
      content: textToSend,
      timestamp: new Date(),
    };

    // Always auto-scroll when user sends a message
    shouldAutoScrollRef.current = true;

    setMessages((prev) => [...prev, userMessage]);
    setInput('');
    setIsLoading(true);
    setError(null);
    setShowQuickReplies(false);

    try {
      const response = await fetch('http://localhost:8000/api/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          message: userMessage.content,
          conversation_history: messages.map((m) => ({
            role: m.role,
            content: m.content,
          })),
          language,
        }),
      });

      if (!response.ok) {
        throw new Error('Failed to get response');
      }

      const data = await response.json();

      const assistantMessage: Message = {
        role: 'assistant',
        content: data.response,
        timestamp: new Date(),
      };

      setMessages((prev) => [...prev, assistantMessage]);
    } catch (err) {
      setError(t.error);
      console.error('Chat error:', err);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  const handleQuickReply = (text: string) => {
    sendMessage(text);
  };

  const getStatusText = () => {
    if (apiStatus === 'checking') return t.statusConnecting;
    if (apiStatus === 'online') return t.statusOnline;
    return t.statusOffline;
  };

  const handleNewChat = () => {
    setMessages([]);
    setShowQuickReplies(true);
    setError(null);
    localStorage.removeItem('taharrur_messages');
  };

  return (
    <section className="chat-wrapper">
      <div className="chat-header">
        <div className="chat-header-title">
          <span>{t.chatTitle}</span>
          <span>{t.chatSubtitle}</span>
        </div>
        <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
          <button onClick={handleNewChat} className="btn-new-chat" title={t.newChat}>
            ➕ {t.newChat}
          </button>
          <div className={`chat-status ${apiStatus === 'offline' ? 'offline' : ''}`}>
            <span className={`status-dot ${apiStatus === 'offline' ? 'offline' : ''}`}></span>
            <span>{getStatusText()}</span>
          </div>
        </div>
      </div>

      <div ref={chatLogRef} className="chat-log">
        {messages.length === 0 && (
          <>
            <div className="bubble-row bot">
              <div className="avatar bot">ت</div>
              <div className="bubble bot">
                {t.welcomeMessage}
                <small>{t.welcomeQuestion}</small>
              </div>
            </div>

            {showQuickReplies && (
              <div className="quick-replies">
                {quickReplies.map((reply, index) => (
                  <button
                    key={index}
                    className="chip"
                    onClick={() => handleQuickReply(reply)}
                    disabled={isLoading}
                  >
                    {reply}
                  </button>
                ))}
              </div>
            )}

            <div className="system-note">{t.systemNote}</div>
          </>
        )}

        {messages.map((message, index) => (
          <div key={index} className={`bubble-row ${message.role === 'user' ? 'user' : 'bot'}`}>
            <div className={`avatar ${message.role === 'user' ? 'user' : 'bot'}`}>
              {message.role === 'user' ? 'أنت' : 'ت'}
            </div>
            <div className={`bubble ${message.role === 'user' ? 'user' : 'bot'}`}>
              {message.role === 'assistant' ? (
                <ReactMarkdown remarkPlugins={[remarkGfm]}>
                  {message.content}
                </ReactMarkdown>
              ) : (
                message.content
              )}
            </div>
          </div>
        ))}

        {isLoading && (
          <div className="bubble-row bot">
            <div className="avatar bot">ت</div>
            <div className="bubble bot thinking">{t.thinking}</div>
          </div>
        )}

        {error && (
          <div className="system-note error">{error}</div>
        )}

        <div ref={messagesEndRef} />
      </div>

      <div className="chat-input-bar">
        <div className="input-row">
          <input
            className="input-field"
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder={t.placeholder}
            disabled={isLoading}
            autoComplete="off"
          />
          <button
            className="btn-send"
            onClick={() => sendMessage()}
            disabled={!input.trim() || isLoading}
          >
            <span className="send-icon">➤</span>
            <span>{t.send}</span>
          </button>
        </div>
        <div className="input-hint">
          <span className="hint-dot"></span>
          <span>{t.inputHint}</span>
        </div>
      </div>
    </section>
  );
};
