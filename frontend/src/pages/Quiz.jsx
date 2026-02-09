import React, { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { getQuestions, submitAnswers, getRecommendations, getRecommendationsStream } from '../services/api';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import rehypeHighlight from 'rehype-highlight';
import 'highlight.js/styles/github-dark.css';

const CustomMarkdown = ({ children }) => {
  return (
    <div style={{ lineHeight: '1.8' }}>
      <ReactMarkdown
        remarkPlugins={[remarkGfm]}
        rehypePlugins={[rehypeHighlight]}
        components={{
          p: ({ node, ...props }) => (
            <p 
              style={{ 
                marginBottom: '12px',
                whiteSpace: 'pre-wrap',
                wordWrap: 'break-word',
                overflowWrap: 'break-word'
              }} 
              {...props} 
            />
          ),
          ul: ({ node, ...props }) => <ul style={{ marginBottom: '12px', paddingLeft: '24px' }} {...props} />,
          ol: ({ node, ...props }) => <ol style={{ marginBottom: '12px', paddingLeft: '24px' }} {...props} />,
          li: ({ node, ...props }) => <li style={{ marginBottom: '8px' }} {...props} />,
        }}
      >
        {children}
      </ReactMarkdown>
    </div>
  );
};

const Quiz = () => {
  const { courseId } = useParams();
  const [questions, setQuestions] = useState([]);
  const [answers, setAnswers] = useState({});
  const [loading, setLoading] = useState(true);
  const [result, setResult] = useState(null);
  const [showRecommendations, setShowRecommendations] = useState(false);
  const [recommendations, setRecommendations] = useState('');
  const [loadingRecommendations, setLoadingRecommendations] = useState(false);
  const { user, refreshUser } = useAuth();
  const navigate = useNavigate();

  useEffect(() => {
    fetchQuestions();
  }, [courseId, user]);

  const fetchQuestions = async () => {
    if (!user) return;
    try {
      const data = await getQuestions(courseId, user.id);
      setQuestions(data.questions);
    } catch (err) {
      console.error('获取题目失败', err);
    } finally {
      setLoading(false);
    }
  };

  const handleAnswerChange = (questionId, answer) => {
    setAnswers(prev => ({ ...prev, [questionId]: answer }));
  };

  const handleSubmit = async () => {
    try {
      const response = await submitAnswers(courseId, answers, user.id);
      setResult(response.result);

      refreshUser();

      if (response.result.wrong > 0) {
        setShowRecommendations(true);
        setLoadingRecommendations(true);
        setRecommendations('');

        try {
          await getRecommendationsStream(courseId, user.id, (chunk) => {
            // 将占位符替换回换行符
            const processedChunk = chunk.replace(/<\|newline\|>/g, '\n');
            setRecommendations(prev => prev + processedChunk);
          });
        } catch (err) {
          console.error('流式获取推荐失败，尝试降级:', err);
          try {
            const recData = await getRecommendations(courseId, user.id);
            setRecommendations(recData.recommendations);
          } catch (fallbackErr) {
            console.error('获取推荐失败', fallbackErr);
            setRecommendations('抱歉，获取学习建议失败，请稍后再试。');
          }
        } finally {
          setLoadingRecommendations(false);
        }
      }
    } catch (err) {
      console.error('提交答案失败', err);
      alert('提交失败，请重试');
    }
  };

  const handleRetake = () => {
    setAnswers({});
    setResult(null);
    setShowRecommendations(false);
    setRecommendations('');
    setLoadingRecommendations(false);
    fetchQuestions();
  };

  if (loading) return <div className="container">加载中...</div>;
  if (questions.length === 0) return <div className="container">暂无题目</div>;

  return (
    <div className="container">
      <div className="header">
        <div>
          <button onClick={() => navigate(`/course/${courseId}`)} style={{ background: 'none', border: 'none', color: '#1a73e8', cursor: 'pointer', marginRight: 10 }}>
            ← 返回课程
          </button>
          <h1 style={{ display: 'inline-block' }}>课程测试</h1>
        </div>
      </div>

      {result ? (
        <div>
          <div className={`score-result ${result.passed ? 'passed' : 'failed'}`}>
            <h2>测试结果</h2>
            <div className="score">{result.score}%</div>
            <p>答对: {result.correct} | 答错: {result.wrong}</p>
            {result.passed ? (
              <p style={{ color: '#28a745', fontWeight: 'bold', marginTop: 20 }}>
                🎉 恭喜！您已通过测试
              </p>
            ) : (
              <p style={{ color: '#dc3545', fontWeight: 'bold', marginTop: 20 }}>
                未通过，请复习后再次尝试
              </p>
            )}
            <button
              onClick={handleRetake}
              className="btn btn-primary"
              style={{ marginTop: 30 }}
            >
              重新测试
            </button>
          </div>

          {showRecommendations && (
            <div className="card" style={{ marginTop: 30 }}>
              <h2>💡 学习建议</h2>
              {loadingRecommendations && recommendations === '' ? (
                <div style={{ textAlign: 'center', padding: '40px', color: '#666' }}>
                  <span style={{ animation: 'pulse 1.5s infinite', fontSize: '24px', marginRight: '10px' }}>💡</span>
                  <span>正在分析您的答题情况并生成学习建议...</span>
                </div>
              ) : (
                <div style={{ marginTop: 15 }}>
                  <CustomMarkdown>
                    {recommendations}
                  </CustomMarkdown>
                </div>
              )}
            </div>
          )}
        </div>
      ) : (
        <div>
          <div className="card">
            <h2>请回答以下问题</h2>
            <p style={{ color: '#666', marginBottom: 20 }}>
              共{questions.length}题，答对{90}%及以上即可通过
            </p>
            {questions.map((question, index) => (
              <div key={question.id} className="quiz-question">
                <h4>{index + 1}. {question.question}</h4>
                <div className="quiz-options">
                  {question.options.map((option, optionIndex) => {
                    if (!option || !option.trim()) return null;
                    return (
                      <div key={optionIndex} className="quiz-option">
                        <label style={{ display: 'flex', alignItems: 'center', cursor: 'pointer' }}>
                          <input
                            type="radio"
                            name={question.id}
                            value={optionIndex}
                            onChange={(e) => handleAnswerChange(question.id, parseInt(e.target.value))}
                            checked={answers[question.id] === optionIndex}
                            style={{ marginRight: 10 }}
                          />
                          {option}
                        </label>
                      </div>
                    );
                  })}
                </div>
              </div>
            ))}
            <button
              onClick={handleSubmit}
              className="btn btn-primary"
              style={{ marginTop: 20, width: '200px', display: 'block', margin: '20px auto' }}
              disabled={Object.keys(answers).length === 0}
            >
              提交答案
            </button>
          </div>
        </div>
      )}
    </div>
  );
};

export default Quiz;