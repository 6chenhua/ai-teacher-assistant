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
    <div style={{ maxWidth: 400, margin: '100px auto', padding: 30 }}>
      <div className="card">
        <h2 style={{ marginBottom: 20, textAlign: 'center' }}>登录</h2>
        
        {error && (
          <div style={{ 
            color: '#dc3545', 
            marginBottom: 15, 
            textAlign: 'center',
            padding: '10px',
            border: '1px solid #dc3545',
            borderRadius: '4px',
            backgroundColor: '#f8d7da'
          }}>
            <strong>错误：</strong> {error}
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
              placeholder="请输入用户名"
              style={loading ? { backgroundColor: '#f0f0f0' } : {}}
            />
          </div>
          <div className="form-group">
            <label>密码</label>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              disabled={loading}
              placeholder="请输入密码"
              style={loading ? { backgroundColor: '#f0f0f0' } : {}}
            />
          </div>
          <button 
            type="submit" 
            className="btn btn-primary" 
            style={{ width: '100%' }}
            disabled={loading}
          >
            {loading ? '登录中...' : '登录'}
          </button>
        </form>
        
        <div style={{ textAlign: 'center', marginTop: 15, fontSize: '14px', color: '#666' }}>
          <p style={{ marginBottom: 10 }}>
            还没有账号？ <Link to="/register">立即注册</Link>
          </p>
          <p style={{ marginBottom: 0 }}>
            <strong>提示：</strong>管理员账号：用户名 <code>1</code>，密码 <code>1</code>
          </p>
        </div>
      </div>
    </div>
  );
};

export default Login;