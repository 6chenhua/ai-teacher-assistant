import React, { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { getCourseDetail, getCourseProgress } from '../services/api';

const CourseDetail = () => {
  const { courseId } = useParams();
  const [course, setCourse] = useState(null);
  const [loading, setLoading] = useState(true);
  const [progress, setProgress] = useState(null);
  const { user } = useAuth();
  const navigate = useNavigate();

  useEffect(() => {
    fetchCourseDetail();
    fetchProgress();
  }, [courseId, user]);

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

  const fetchProgress = async () => {
    if (!user) return;
    try {
      const data = await getCourseProgress(courseId, user.id);
      setProgress(data);
    } catch (err) {
      console.error('获取学习进度失败', err);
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
          <h1 style={{ display: 'inline-block' }}>{course.name}</h1>
        </div>
        <button
          onClick={() => navigate(`/course/${courseId}/quiz`)}
          className="btn btn-primary"
        >
          开始测验
        </button>
      </div>

      {progress && progress.quiz_result?.passed && (
        <div className="card" style={{ backgroundColor: '#d4edda', marginBottom: 20 }}>
          <h3 style={{ color: '#155724', marginBottom: 10 }}>🎉 恭喜！</h3>
          <p style={{ color: '#155724' }}>您已通过本课程测试，成绩: {progress.quiz_result.score}%</p>
        </div>
      )}

      <div className="card">
        <h2>课程详情</h2>
        <p style={{ color: '#666', marginTop: 10 }}>{course.description}</p>
        <div style={{ marginTop: 15 }}>
          {course.tags?.map((tag, index) => (
            <span key={index} className="tag">{tag}</span>
          ))}
        </div>
        <div style={{ marginTop: 20 }}>
          <button
            onClick={() => navigate(`/course/${courseId}/chat`)}
            className="btn btn-primary"
            style={{ marginRight: 10 }}
          >
            开始AI问答
          </button>
          <button
            onClick={() => navigate(`/course/${courseId}/quiz`)}
            className="btn btn-primary"
          >
            开始测验
          </button>
        </div>
      </div>
    </div>
  );
};

export default CourseDetail;