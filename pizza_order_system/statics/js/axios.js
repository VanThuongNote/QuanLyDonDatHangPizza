import axios from 'axios';

// Create an axios instance with baseURL
const axiosInstance = axios.create({
    baseURL: 'http://127.0.0.1:8000/api', // Adjust if your backend port is different
    timeout: 10000,
    headers: {
        'Content-Type': 'application/json',
    }
});

// Request Interceptor: add token to headers
axiosInstance.interceptors.request.use(
    (config) => {
        const token = localStorage.getItem('token');
        if (token) {
            config.headers['Authorization'] = `Bearer ${token}`; // or `Token ${token}` depending on your backend
        }
        return config;
    },
    (error) => {
        return Promise.reject(error);
    }
);

// Response Interceptor: handle 401 Unauthorized errors
axiosInstance.interceptors.response.use(
    (response) => {
        return response;
    },
    (error) => {
        if (error.response && error.response.status === 401) {
            console.error('Unauthorized! Redirecting to login...');
            // Optional: Remove token if it's invalid
            localStorage.removeItem('token');
            // Redirect to login page if needed
            // window.location.href = '/login'; 
        }
        return Promise.reject(error);
    }
);

export default axiosInstance;
