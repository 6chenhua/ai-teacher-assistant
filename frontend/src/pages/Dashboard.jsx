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
      // 强制重新渲染以更新课程排序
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

  if (loading) return <div className="container">加载中...</div>;

  return (
    <div className="container">
      <div className="header">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <h1>AI教学助手</h1>
          <div style={{ display: 'flex', alignItems: 'center', gap: '15px' }}>
            <span>欢迎, {user?.username}</span>
            <button onClick={handleLogout} className="btn btn-secondary">
              退出登录
            </button>
          </div>
        </div>
      </div>

      <div style={{ marginBottom: 30 }}>
        <h2>我的学习进度</h2>
        {user?.course_progress && Object.keys(user.course_progress).length > 0 ? (
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(200px, 1fr))', gap: 15, marginTop: 15 }}>
            {Object.entries(user.course_progress).map(([courseId, progress]) => {
              const course = courses.find(c => c.id === courseId);
              const courseName = course ? course.name : `课程 ${courseId}`;
              return (
                <div key={courseId} className="card" style={{ marginBottom: 0 }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <div>
                      <div style={{ fontWeight: 'bold' }}>{courseName}</div>
                      <div style={{ fontSize: 14, color: '#666' }}>
                        {progress.completed ? '✓ 已完成' : '进行中'}
                      </div>
                    </div>
                    <div style={{ fontSize: 24, fontWeight: 'bold', color: progress.completed ? '#28a745' : '#dc3545' }}>
                      {progress.score?.toFixed(0)}%
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        ) : (
          <p style={{ color: '#666', marginTop: 15 }}>还没有开始学习任何课程</p>
        )}
      </div>

      <div>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <h2>可选课程</h2>
          <UploadCourse onUploadSuccess={fetchCourses} />
        </div>
        <div className="course-grid" style={{ marginTop: 15 }}>
          {sortedCourses.map((course) => {
            const progress = user?.course_progress?.[course.id];
            const isCompleted = progress?.completed;
            const score = progress?.score?.toFixed(0);

            return (
              <div key={course.id} className="course-card">
                <div className="card-header" style={{ position: 'relative', display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                  <h3>{course.name}</h3>
                  {isCompleted && (
                    <div style={{
                      backgroundColor: '#28a745',
                      color: 'white',
                      padding: '4px 12px',
                      borderRadius: '4px',
                      fontSize: '12px',
                      fontWeight: 'bold',
                      display: 'flex',
                      alignItems: 'center',
                      gap: '4px'
                    }}>
                      ✓ 已完成 {score}%
                    </div>
                  )}
                </div>
               <div className="card-body">
                 <p style={{ color: '#666', marginBottom: 10 }}>{course.description}</p>
                 <div style={{ marginBottom: 15 }}>
                   {course.tags?.map((tag, index) => (
                     <span key={index} className="tag">{tag}</span>
                   ))}
                 </div>
                 <div style={{ display: 'flex', gap: '10px' }}>
                   <button
                     onClick={() => navigate(`/course/${course.id}/chat`)}
                     className="btn btn-primary"
                     style={{ flex: 1 }}
                   >
                     AI问答
                   </button>
                   <button
                     onClick={() => navigate(`/course/${course.id}/quiz`)}
                     className="btn btn-primary"
                     style={{ flex: 1 }}
                   >
                     开始测验
                   </button>
                 </div>
               </div>
            </div>
            );
          })}
        </div>
        {courses.length === 0 && (
          <p style={{ color: '#666', marginTop: 15 }}>暂无课程</p>
        )}
      </div>
    </div>
  );
};

export default Dashboard;