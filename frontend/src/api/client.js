import axios from 'axios';

const apiClient = axios.create({
  baseURL: '/api',
  timeout: 300000,
});

export const uploadAudio = async (file, onProgress) => {
  const formData = new FormData();
  formData.append('audio', file);

  const response = await apiClient.post('/upload', formData, {
    onUploadProgress: (progressEvent) => {
      if (onProgress && progressEvent.total) {
        const percent = Math.round((progressEvent.loaded * 100) / progressEvent.total);
        onProgress(percent);
      }
    },
  });
  return response.data;
};

export const mixAudio = async (data) => {
  const response = await apiClient.post('/mix', data);
  return response.data;
};

export default apiClient;
