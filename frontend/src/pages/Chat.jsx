import React, { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { getCourseDetail, sendMessage } from '../services/api';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import rehypeHighlight from 'rehype-highlight';
import 'highlight.js/styles/github-dark.css';

const Chat = () => {
  const { courseId } = useParams();
  const [course, setCourse] = useState(null);
  const [messages, setMessages] = useState([]);
  const [inputMessage, setInputMessage] = useState('');
  const [loading, setLoading] = useState(true);
  const [sending, setSending] = useState(false);
  const { user } = useAuth();
  const navigate = useNavigate();

  useEffect(() => {
    fetchCourseDetail();
  }, [courseId]);

  const fetchCourseDetail = async () => {
    try {
      const data = await getCourseDetail(courseId);
      setCourse(data);
    } catch (err) {
      console.error('获取课程详情失败', err);
    } finally {
      setLoading(false);
    }
  };

  const handleSendMessage = async (e) => {
    e.preventDefault();
    if (!inputMessage.trim() || sending) return;

    const userMsg = { role: 'user', content: inputMessage };
    setMessages([...messages, userMsg]);
    setInputMessage('');
    setSending(true);

    try {
      const response = await sendMessage(courseId, inputMessage);
      const assistantMsg = { role: 'assistant', content: response.response };
      setMessages(prev => [...prev, assistantMsg]);
    } catch (err) {
      console.error('发送消息失败', err);
      setMessages(prev => [...prev, { role: 'assistant', content: '抱歉,发送消息失败，请稍后再试。' }]);
    } finally {
      setSending(false);
    }
  };

  if (loading) return <div className="container">加载中...</div>;
  if (!course) return <div className="container">课程不存在</div>;

  return (
    <div className="container">
      <div className="header" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <div>
          <button onClick={() => navigate('/')} style={{ background: 'none', border: 'none', color: '#1a73e8', cursor: 'pointer', marginRight: 10 }}>
            ← 返回首页
          </button>
          <h1 style={{ display: 'inline-block' }}>{course.name} - AI问答</h1>
        </div>
        <button
          onClick={() => navigate(`/course/${courseId}/quiz`)}
          className="btn btn-primary"
        >
          开始测验
        </button>
      </div>

      <div className="card">
        <div className="chat-container">
          <div className="chat-messages">
            {messages.length === 0 && (
              <div style={{ textAlign: 'center', color: '#999', marginTop: 50 }}>
                <div style={{ fontSize: '48px', marginBottom: '20px' }}>💬</div>
                <div style={{ fontSize: '18px' }}>我是AI学习助手</div>
                <div style={{ fontSize: '14px', marginTop: '10px' }}>向我问任何关于本课程的问题</div>
              </div>
            )}
            {messages.map((msg, index) => (
              <div key={index} className={`chat-message ${msg.role}`}>
                {msg.role === 'assistant' ? (
                  <ReactMarkdown
                    remarkPlugins={[remarkGfm]}
                    rehypePlugins={[rehypeHighlight]}
                  >
                    {msg.content}
                  </ReactMarkdown>
                ) : (
                  msg.content
                )}
              </div>
            ))}
            {sending && (
              <div className="chat-message assistant">
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                  <span style={{ animation: 'pulse 1.5s infinite', fontSize: '18px' }}>💭</span>
                  <span>正在思考...</span>
                </div>
              </div>
            )}
          </div>
          <form onSubmit={handleSendMessage}>
            <div className="chat-input-container">
              <input
                type="text"
                value={inputMessage}
                onChange={(e) => setInputMessage(e.target.value)}
                placeholder="输入你的问题..."
                disabled={sending}
                autoFocus
              />
              <button type="submit" className="btn btn-primary" disabled={sending}>
                发送
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  );
};

export default Chat;