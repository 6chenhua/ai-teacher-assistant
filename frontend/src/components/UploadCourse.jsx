import React, { useState } from 'react';

const UploadCourse = ({ onUploadSuccess }) => {
  const [showModal, setShowModal] = useState(false);
  const [lectureFile, setLectureFile] = useState(null);
  const [questionFile, setQuestionFile] = useState(null);
  const [courseName, setCourseName] = useState('');
  const [courseDescription, setCourseDescription] = useState('');
  const [courseTags, setCourseTags] = useState('');
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');

  const handleFileChange = (event, type) => {
    const file = event.target.files[0];
    if (type === 'lecture') {
      setLectureFile(file);
    } else if (type === 'question') {
      setQuestionFile(file);
    }
  };

  const validateFiles = () => {
    if (!lectureFile) {
      setError('请选择讲义文件');
      return false;
    }

    if (!courseName || !courseName.trim()) {
      setError('请输入课程名称');
      return false;
    }

    const allowedExtensions = ['pdf', 'txt', 'md', 'json'];
    const lectureExt = lectureFile.name.split('.').pop().toLowerCase();

    if (!allowedExtensions.includes(lectureExt)) {
      setError('讲义文件格式不支持。支持的格式：PDF, TXT, MD, JSON');
      return false;
    }

    if (questionFile) {
      const questionExt = questionFile.name.split('.').pop().toLowerCase();
      if (!allowedExtensions.includes(questionExt)) {
        setError('题目文件格式不支持。支持的格式：PDF, TXT, MD, JSON');
        return false;
      }
    }

    return true;
  };

  const handleSubmit = async (event) => {
    event.preventDefault();

    if (!validateFiles()) {
      return;
    }

    setUploading(true);
    setError('');
    setSuccess('');

    try {
      const formData = new FormData();
      formData.append('lecture_file', lectureFile);

      if (questionFile) {
        formData.append('question_file', questionFile);
      }

      if (courseName) {
        formData.append('course_name', courseName);
      }

      if (courseDescription) {
        formData.append('course_description', courseDescription);
      }

      if (courseTags) {
        formData.append('course_tags', courseTags);
      }

      const response = await fetch('http://localhost:5050/api/upload/course', {
        method: 'POST',
        body: formData,
      });

      let data;
      const contentType = response.headers.get('content-type');
      if (contentType && contentType.includes('application/json')) {
        data = await response.json();
      } else {
        const text = await response.text();
        data = { error: text || '服务器返回错误格式' };
      }

      if (response.ok) {
        setSuccess('课程上传成功！');
        onUploadSuccess && onUploadSuccess();

        setTimeout(() => {
          setShowModal(false);
          resetForm();
        }, 2000);
      } else {
        const errorMsg = data.error || data.message || `上传失败 (状态码: ${response.status})`;
        setError(errorMsg);
      }
    } catch (err) {
      console.error('Upload error details:', err);
      if (err.name === 'TypeError' && err.message.includes('Failed to fetch')) {
        setError('无法连接到服务器，请确认后端服务已启动');
      } else {
        setError('上传失败：' + (err.message || '未知错误'));
      }
    } finally {
      setUploading(false);
    }
  };

  const resetForm = () => {
    setLectureFile(null);
    setQuestionFile(null);
    setCourseName('');
    setCourseDescription('');
    setCourseTags('');
    setError('');
    setSuccess('');
  };

  const FileUploadBox = ({ file, type, label, icon }) => {
    const handleChange = (e) => handleFileChange(e, type);

    return (
      <div 
        onClick={() => document.getElementById(`file-${type}`).click()}
        style={{
          border: '2px dashed #d0d0d0',
          borderRadius: '8px',
          padding: '30px',
          textAlign: 'center',
          cursor: 'pointer',
          backgroundColor: file ? '#f0f8ff' : '#fafafa',
          transition: 'all 0.3s ease',
        }}
        onMouseEnter={(e) => {
          e.currentTarget.style.borderColor = '#1a73e8';
          e.currentTarget.style.backgroundColor = file ? '#e6f2ff' : '#f5f8ff';
        }}
        onMouseLeave={(e) => {
          e.currentTarget.style.borderColor = '#d0d0d0';
          e.currentTarget.style.backgroundColor = file ? '#f0f8ff' : '#fafafa';
        }}
      >
        <input
          id={`file-${type}`}
          type="file"
          accept=".pdf,.txt,.md,.json"
          onChange={handleChange}
          style={{ display: 'none' }}
        />
        
        {file ? (
          <div style={{ color: '#28a745' }}>
            <div style={{ fontSize: '48px', marginBottom: '10px' }}>✓</div>
            <div style={{ fontWeight: '600', marginBottom: '5px' }}>{file.name}</div>
            <div style={{ fontSize: '14px', color: '#666' }}>
              {(file.size / 1024).toFixed(2)} KB
            </div>
          </div>
        ) : (
          <div>
            <div style={{ fontSize: '48px', marginBottom: '10px' }}>{icon}</div>
            <div style={{ fontWeight: '600', marginBottom: '5px' }}>{label}</div>
            <div style={{ fontSize: '12px', color: '#999' }}>
              点击选择文件 或 拖拽文件到此处
            </div>
            <div style={{ fontSize: '11px', color: '#bbb', marginTop: '5px' }}>
              支持 PDF, TXT, MD, JSON 格式
            </div>
          </div>
        )}
      </div>
    );
  };

  if (!showModal) {
    return (
      <button
        className="btn btn-success"
        onClick={() => setShowModal(true)}
        style={{
          marginBottom: '20px',
          padding: '12px 24px',
          fontSize: '15px',
          borderRadius: '8px',
          display: 'flex',
          alignItems: 'center',
          gap: '8px',
          backgroundColor: '#28a745',
          border: 'none',
          color: 'white',
          cursor: 'pointer',
          fontWeight: '600',
          transition: 'all 0.3s ease',
        }}
        onMouseEnter={(e) => {
          e.currentTarget.style.backgroundColor = '#218838';
          e.currentTarget.style.transform = 'translateY(-2px)';
          e.currentTarget.style.boxShadow = '0 4px 12px rgba(40, 167, 69, 0.4)';
        }}
        onMouseLeave={(e) => {
          e.currentTarget.style.backgroundColor = '#28a745';
          e.currentTarget.style.transform = 'translateY(0)';
          e.currentTarget.style.boxShadow = 'none';
        }}
      >
        <span>📤</span>
        上传课程
      </button>
    );
  }

  return (
    <div 
      style={{
        position: 'fixed',
        top: 0,
        left: 0,
        right: 0,
        bottom: 0,
        backgroundColor: 'rgba(0, 0, 0, 0.5)',
        display: 'flex',
        justifyContent: 'center',
        alignItems: 'center',
        zIndex: 1000,
        backdropFilter: 'blur(4px)',
      }}
    >
      <div
        style={{
          background: 'white',
          borderRadius: '12px',
          width: '90%',
          maxWidth: '700px',
          maxHeight: '90vh',
          overflowY: 'auto',
          boxShadow: '0 8px 32px rgba(0, 0, 0, 0.2)',
          animation: 'modalSlideIn 0.3s ease',
        }}
      >
        <div 
          style={{
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center',
            padding: '24px 30px',
            borderBottom: '1px solid #e0e0e0',
            background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
            borderRadius: '12px 12px 0 0',
            color: 'white',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
            <span style={{ fontSize: '28px' }}>📚</span>
            <h2 style={{ margin: 0, fontSize: '22px', fontWeight: '600' }}>
              上传新课程
            </h2>
          </div>
          <button
            onClick={() => {
              setShowModal(false);
              resetForm();
            }}
            style={{
              background: 'none',
              color: 'white',
              border: 'none',
              fontSize: '32px',
              cursor: 'pointer',
              padding: '0',
              width: '32px',
              height: '32px',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              opacity: 0.8,
              transition: 'opacity 0.2s',
            }}
            onMouseEnter={(e) => e.currentTarget.style.opacity = '1'}
            onMouseLeave={(e) => e.currentTarget.style.opacity = '0.8'}
          >
            ×
          </button>
        </div>

        <form onSubmit={handleSubmit} style={{ padding: '30px' }}>
          {error && (
            <div 
              style={{
                padding: '12px 16px',
                borderRadius: '8px',
                marginBottom: '20px',
                backgroundColor: '#fee',
                color: '#c33',
                borderLeft: '4px solid #c33',
                display: 'flex',
                alignItems: 'center',
                gap: '10px',
              }}
            >
              <span style={{ fontSize: '18px' }}>❌</span>
              <span>{error}</span>
            </div>
          )}

          {success && (
            <div 
              style={{
                padding: '12px 16px',
                borderRadius: '8px',
                marginBottom: '20px',
                backgroundColor: '#e6ffed',
                color: '#28a745',
                borderLeft: '4px solid #28a745',
                display: 'flex',
                alignItems: 'center',
                gap: '10px',
              }}
            >
              <span style={{ fontSize: '18px' }}>✅</span>
              <span>{success}</span>
            </div>
          )}

          <div style={{ marginBottom: '25px' }}>
            <label 
              style={{ 
                display: 'block', 
                marginBottom: '10px', 
                fontWeight: '600', 
                color: '#666',
                fontSize: '14px'
              }}
            >
              讲义文件 <span style={{ color: '#dc3545' }}>*</span>
            </label>
            <FileUploadBox 
              file={lectureFile} 
              type="lecture" 
              label="上传讲义" 
              icon="📄"
            />
          </div>

          <div style={{ marginBottom: '25px' }}>
            <label 
              style={{ 
                display: 'block', 
                marginBottom: '10px', 
                fontWeight: '600', 
                color: '#666',
                fontSize: '14px'
              }}
            >
              题目文件（可选）
            </label>
            <FileUploadBox 
              file={questionFile} 
              type="question" 
              label="上传题目" 
              icon="❓"
            />
            <p style={{ 
              fontSize: '12', 
              color: '#888', 
              marginTop: '8px',
              fontStyle: 'italic'
            }}>
              ℹ️ 不提供题目文件时，系统将根据讲义内容自动生成练习题
            </p>
          </div>

          <div style={{ 
            padding: '20px',
            backgroundColor: '#f8f9fa',
            borderRadius: '8px',
            marginBottom: '25px',
            borderLeft: '4px solid #667eea'
          }}>
            <label 
              style={{ 
                display: 'block', 
                marginBottom: '15px', 
                fontWeight: '600',
                color: '#666',
                fontSize: '14px'
              }}
            >
              课程信息（可选，系统可自动生成）
            </label>
            <p style={{
              fontSize: '12',
              color: '#666',
              marginBottom: '15px',
              lineHeight: '1.6'
            }}>
              💡 只需填写课程名称，系统会自动生成课程描述和标签。
            </p>

            <div style={{ marginBottom: '12px' }}>
              <input
                type="text"
                value={courseName}
                onChange={(e) => setCourseName(e.target.value)}
                placeholder="课程名称（必填）"
                required
                style={{
                  width: '100%',
                  padding: '10px 12px',
                  border: '1px solid #ddd',
                  borderRadius: '6px',
                  fontSize: '14px',
                  fontFamily: 'inherit',
                  transition: 'border-color 0.3s',
                  boxSizing: 'border-box',
                }}
                onFocus={(e) => e.currentTarget.style.borderColor = '#667eea'}
                onBlur={(e) => e.currentTarget.style.borderColor = '#ddd'}
              />
            </div>

            <div style={{ marginBottom: '12px' }}>
              <textarea
                value={courseDescription}
                onChange={(e) => setCourseDescription(e.target.value)}
                placeholder="课程描述（可选，AI将自动生成）"
                rows="3"
                style={{
                  width: '100%',
                  padding: '10px 12px',
                  border: '1px solid #ddd',
                  borderRadius: '6px',
                  fontSize: '14px',
                  fontFamily: 'inherit',
                  resize: 'vertical',
                  transition: 'border-color 0.3s',
                  boxSizing: 'border-box',
                }}
                onFocus={(e) => e.currentTarget.style.borderColor = '#667eea'}
                onBlur={(e) => e.currentTarget.style.borderColor = '#ddd'}
              />
            </div>

            <div>
              <input
                type="text"
                value={courseTags}
                onChange={(e) => setCourseTags(e.target.value)}
                placeholder="课程标签（可选，用逗号分隔）"
                style={{
                  width: '100%',
                  padding: '10px 12px',
                  border: '1px solid #ddd',
                  borderRadius: '6px',
                  fontSize: '14px',
                  fontFamily: 'inherit',
                  transition: 'border-color 0.3s',
                  boxSizing: 'border-box',
                }}
                onFocus={(e) => e.currentTarget.style.borderColor = '#667eea'}
                onBlur={(e) => e.currentTarget.style.borderColor = '#ddd'}
              />
            </div>
          </div>

          <div style={{ display: 'flex', gap: '10px', justifyContent: 'flex-end', paddingTop: '20px', borderTop: '1px solid #e0e0e0' }}>
            <button
              type="button"
              onClick={() => {
                setShowModal(false);
                resetForm();
              }}
              disabled={uploading}
              style={{
                padding: '12px 24px',
                borderRadius: '6px',
                border: '1px solid #ddd',
                backgroundColor: 'white',
                color: '#666',
                cursor: uploading ? 'not-allowed' : 'pointer',
                fontSize: '14px',
                fontWeight: '500',
                transition: 'all 0.3s',
              }}
              onMouseEnter={(e) => {
                if (!uploading) {
                  e.currentTarget.style.backgroundColor = '#f5f5f5';
                }
              }}
              onMouseLeave={(e) => {
                e.currentTarget.style.backgroundColor = 'white';
              }}
            >
              取消
            </button>
            <button
              type="submit"
              disabled={uploading}
              style={{
                padding: '12px 32px',
                borderRadius: '6px',
                border: 'none',
                backgroundColor: uploading ? '#ccc' : 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
                color: 'white',
                cursor: uploading ? 'not-allowed' : 'pointer',
                fontSize: '14px',
                fontWeight: '600',
                transition: 'all 0.3s',
                boxShadow: '0 4px 15px rgba(102, 126, 234, 0.4)',
              }}
              onMouseEnter={(e) => {
                if (!uploading) {
                  e.currentTarget.style.transform = 'translateY(-2px)';
                  e.currentTarget.style.boxShadow = '0 6px 20px rgba(102, 126, 234, 0.5)';
                }
              }}
              onMouseLeave={(e) => {
                e.currentTarget.style.transform = 'translateY(0)';
                e.currentTarget.style.boxShadow = '0 4px 15px rgba(102, 126, 234, 0.4)';
              }}
            >
              {uploading ? (
                <span>⏳ 上传中...</span>
              ) : (
                <span>✨ 上传课程</span>
              )}
            </button>
          </div>
        </form>
      </div>
      
      <style>{`
        @keyframes modalSlideIn {
          from {
            opacity: 0;
            transform: translateY(-50px);
          }
          to {
            opacity: 1;
            transform: translateY(0);
          }
        }
      `}</style>
    </div>
  );
};

export default UploadCourse;
