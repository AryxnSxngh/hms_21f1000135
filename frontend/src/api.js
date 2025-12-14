import axios from 'axios';

// Create an axios instance
const api = axios.create({
  baseURL: 'http://127.0.0.1:5000/api', // Your Flask backend URL
  headers: {
    'Content-Type': 'application/json',
  },
});

export default api;