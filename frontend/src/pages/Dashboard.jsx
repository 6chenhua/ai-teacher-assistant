import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { getCourses } from '../services/api';
import UploadCourse from '../components/UploadCourse';

const Dashboard = () => {
  const [courses, setCourses] = useState([]);
  const [loading, setLoading] = useState(true);
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  useEffect(() => {
    fetchCourses();
  }, []);

  useEffect(() => {
    if (user) {
      console.log('User updated:', user.username, user.course_progress);
      setCourses(prev => [...prev]);
    }
  }, [user]);

  const fetchCourses = async () => {
    try {
      const data = await getCourses();
      setCourses(data);
    } catch (err) {
      console.error('获取课程列表失败', err);
    } finally {
      setLoading(false);
    }
  };

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  const sortCourses = (coursesList) => {
    return coursesList.sort((a, b) => {
      const progressA = user?.course_progress?.[a.id];
      const progressB = user?.course_progress?.[b.id];
      const isCompletedA = progressA?.completed;
      const isCompletedB = progressB?.completed;

      if (isCompletedA && !isCompletedB) return 1;
      if (!isCompletedA && isCompletedB) return -1;
      return 0;
    });
  };

  const sortedCourses = sortCourses([...courses]);

  if (loading) {
    return (
      <div className="container" style={{ textAlign: 'center', padding: '100px 0' }}>
        <div className="card">
          <div style={{ fontSize: '48px', marginBottom: '20px' }}>📚</div>
          <div style={{ fontSize: '18px', color: '#999' }}>正在加载课程...</div>
        </div>
      </div>
    );
  }

  return (
    <div className="container">
      <div className="header">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', position: 'relative', zIndex: '1' }}>
          <div>
            <h1>🎓 AI教学助手</h1>
            <div style={{ color: 'rgba(255,255,255,0.9)', marginTop: '8px', fontSize: '14px' }}></div>
          </div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '20px', position: 'relative', zIndex: '1' }}>
            <div style={{ textAlign: 'right', color: 'white' }}>
              <div style={{ fontWeight: '600', fontSize: '16px' }}>{user?.username}</div>
              <div style={{ fontSize: '12px', opacity: '0.9' }}>学习愉快！</div>
            </div>
            <button onClick={handleLogout} className="btn btn-secondary" style={{ padding: '10px 20px' }}>
              退出登录
            </button>
          </div>
        </div>
      </div>

      {/* 学习进度 */}
      <div className="learning-progress">
        <h2>📊 我的学习进度</h2>
        {user?.course_progress && Object.keys(user.course_progress).length > 0 ? (
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(280px, 1fr))', gap: '20px' }}>
            {Object.entries(user.course_progress).map(([courseId, progress]) => {
              const course = courses.find(c => c.id === courseId);
              const courseName = course ? course.name : `课程 ${courseId}`;
              const isCompleted = progress.completed;
              const score = progress.score?.toFixed(0);
              const percentage = isCompleted ? 100 : (score || 0);
              
              return (
                <div key={courseId} className="progress-card">
                  <div className="progress-header">
                    <div className="progress-title">{courseName}</div>
                    <div className={`progress-status ${isCompleted ? 'completed' : 'in-progress'}`}>
                      {isCompleted ? '🎉 已完成' : '📖 学习中'}
                    </div>
                  </div>
                  <div className="progress-content">
                    <div style={{ flex: 1 }}>
                      <div className="progress-bar">
                        <div className="progress-fill" style={{ width: `${percentage}%` }}></div>
                      </div>
                      <div style={{ color: '#999', fontSize: '13px', marginTop: '10px' }}>
                        学习进度：<strong style={{ color: '#FF6B6B' }}>{percentage}%</strong>
                      </div>
                    </div>
                    <div className="progress-circle" style={{ '--progress': percentage }}>
                      {percentage}%
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        ) : (
          <div className="empty-state">
            <div style={{ fontSize: '48px', marginBottom: '16px' }}>📝</div>
            <p>还没有开始学习任何课程</p>
            <p style={{ marginTop: '8px' }}>选择一门课程开始您的学习之旅吧！</p>
          </div>
        )}
      </div>

      {/* 课程列表 */}
      <div className="courses-section">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '25px' }}>
          <h2>📚 可选课程</h2>
          <UploadCourse onUploadSuccess={fetchCourses} />
        </div>
        <div className="course-grid">
          {sortedCourses.map((course) => {
            const progress = user?.course_progress?.[course.id];
            const isCompleted = progress?.completed;
            const score = progress?.score?.toFixed(0);

            return (
              <div key={course.id} className="course-card">
                <div className="card-header">
                  <h3>{course.name}</h3>
                  {isCompleted && (
                    <div style={{
                      background: 'rgba(255,255,255,0.2)',
                      color: 'white',
                      padding: '6px 14px',
                      borderRadius: '20px',
                      fontSize: '12px',
                      fontWeight: '600',
                      display: 'flex',
                      alignItems: 'center',
                      gap: '6px',
                      position: 'relative',
                      zIndex: '1'
                    }}>
                      ✓ 已完成 {score}%
                    </div>
                  )}
                </div>
                <div className="card-body">
                  <p>{course.description}</p>
                  <div style={{ marginBottom: '15px' }}>
                    {course.tags?.map((tag, index) => (
                      <span key={index} className="tag">{tag}</span>
                    ))}
                  </div>
                  <div style={{ display: 'flex', gap: '12px', marginTop: 'auto' }}>
                    <button
                      onClick={() => navigate(`/course/${course.id}/chat`)}
                      className="btn btn-primary"
                      style={{ flex: 1 }}
                    >
                      💬 AI问答
                    </button>
                    <button
                      onClick={() => navigate(`/course/${course.id}/quiz`)}
                      className="btn btn-secondary"
                      style={{ flex: 1 }}
                    >
                      ✏️ 开始测验
                    </button>
                  </div>
                </div>
              </div>
            );
          })}
        </div>
        {courses.length === 0 && (
          <div className="empty-state">
            <div style={{ fontSize: '48px', marginBottom: '16px' }}>📂</div>
            <p>暂无课程</p>
            <p style={{ marginTop: '8px' }}>请上传课程文件或联系管理员添加课程</p>
          </div>
        )}
      </div>
    </div>
  );
};

export default Dashboard;
