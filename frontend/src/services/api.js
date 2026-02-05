import axios from 'axios';

const API_BASE_URL = 'http://localhost:5050/api';

export const register = async (username, password) => {
  const response = await axios.post(`${API_BASE_URL}/users/register`, {
    username,
    password
  });
  return response.data;
};

export const login = async (username, password) => {
  const response = await axios.post(`${API_BASE_URL}/users/login`, {
    username,
    password
  });
  return response.data;
};

export const getCurrentUser = async (userId) => {
  const response = await axios.get(`${API_BASE_URL}/users/me`, {
    params: { user_id: userId }
  });
  return response.data.user;
};

export const getCourses = async () => {
  const response = await axios.get(`${API_BASE_URL}/courses`);
  return response.data.courses;
};

export const getCourseDetail = async (courseId) => {
  const response = await axios.get(`${API_BASE_URL}/courses/${courseId}`);
  return response.data.course;
};

export const getCourseProgress = async (courseId, userId) => {
  const response = await axios.post(`${API_BASE_URL}/courses/${courseId}/progress`, {
    user_id: userId
  });
  return response.data;
};

export const getQuestions = async (courseId, userId) => {
  const response = await axios.post(`${API_BASE_URL}/questions/${courseId}`, {
    user_id: userId
  });
  return response.data;
};

export const submitAnswers = async (courseId, answers, userId) => {
  const response = await axios.post(`${API_BASE_URL}/questions/${courseId}/submit`, {
    user_id: userId,
    answers
  });
  return response.data;
};

export const getRecommendations = async (courseId, userId) => {
  const response = await axios.post(`${API_BASE_URL}/questions/${courseId}/recommendations`, {
    user_id: userId
  });
  return response.data;
};

export const sendMessage = async (courseId, message) => {
  const response = await axios.post(`${API_BASE_URL}/chat/${courseId}`, {
    message
  });
  return response.data;
};