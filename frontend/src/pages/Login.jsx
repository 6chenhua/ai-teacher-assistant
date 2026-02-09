import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { login } from '../services/api';
import { useAuth } from '../context/AuthContext';

const Login = () => {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const { login: authLogin } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    
    if (!username.trim()) {
      setError('请输入用户名');
      return;
    }
    
    if (!password) {
      setError('请输入密码');
      return;
    }
    
    setLoading(true);
    try {
      const response = await login(username, password);
      authLogin(response.user);
      navigate('/');
    } catch (err) {
      let errorMsg = '登录失败';
      if (err.response) {
        errorMsg = err.response.data?.error || err.response.data?.message || '登录失败，请检查用户名和密码';
      } else if (err.request) {
        errorMsg = '网络错误，请检查后端服务是否启动';
      } else {
        errorMsg = err.message || '未知错误';
      }
      setError(errorMsg);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="login-container">
      <div className="login-card">
        <div className="card-title">🌸 AI教学助手</div>
        <div className="card-subtitle">欢迎回来，开始学习之旅</div>
        
        {error && (
          <div className="alert alert-danger" style={{ textAlign: 'center' }}>
            {error}
          </div>
        )}
        
        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label>用户名</label>
            <input
              type="text"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              disabled={loading}
              placeholder="请输入您的用户名"
              autoComplete="username"
            />
          </div>
          
          <div className="form-group">
            <label>密码</label>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              disabled={loading}
              placeholder="请输入您的密码"
              autoComplete="current-password"
            />
          </div>
          
          <button 
            type="submit" 
            className="btn btn-primary" 
            style={{ width: '100%', padding: '14px 24px', fontSize: '16px' }}
            disabled={loading}
          >
            {loading ? '登录中...' : '🚀 开始学习'}
          </button>
        </form>
        
        <div className="login-footer">
          <p style={{ marginBottom: '10px' }}>
            还没有账号？ <Link to="/register" className="link">立即注册</Link>
          </p>
          {/*<p style={{ marginBottom: '0', color: '#999', fontSize: '12px' }}>*/}
          {/*  <strong style={{ color: '#FF6B6B' }}>提示：</strong>管理员账号：用户名 <code className="inline-code">1</code>，密码 <code className="inline-code">1</code>*/}
          {/*</p>*/}
        </div>
      </div>
    </div>
  );
};

export default Login;
