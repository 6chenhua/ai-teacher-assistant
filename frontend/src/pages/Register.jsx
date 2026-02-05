import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { register } from '../services/api';
import { useAuth } from '../context/AuthContext';

const Register = () => {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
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
    
    if (password !== confirmPassword) {
      setError('两次密码输入不一致');
      return;
    }
    
    setLoading(true);
    try {
      const response = await register(username, password);
      authLogin(response.user);
      navigate('/');
    } catch (err) {
      let errorMsg = '注册失败';
      if (err.response) {
        if (err.response.status === 422) {
          errorMsg = '该用户名已被注册，请使用其他用户名';
        } else {
          errorMsg = err.response.data?.error || err.response.data?.message || errorMsg;
        }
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
        <h2 style={{ marginBottom: 20, textAlign: 'center' }}>注册</h2>
        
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
          <div className="form-group">
            <label>确认密码</label>
            <input
              type="password"
              value={confirmPassword}
              onChange={(e) => setConfirmPassword(e.target.value)}
              disabled={loading}
              placeholder="请再次输入密码"
              style={loading ? { backgroundColor: '#f0f0f0' } : {}}
            />
          </div>
          <button 
            type="submit" 
            className="btn btn-primary" 
            style={{ width: '100%' }}
            disabled={loading}
          >
            {loading ? '注册中...' : '注册'}
          </button>
        </form>
        
        <div style={{ textAlign: 'center', marginTop: 15, fontSize: '14px', color: '#666' }}>
          <p style={{ marginBottom: 0 }}>
            已有账号？ <Link to="/login">立即登录</Link>
          </p>
        </div>
      </div>
    </div>
  );
};

export default Register;