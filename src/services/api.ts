
import axios from 'axios';

const api = axios.create({
  baseURL: 'http://192.168.1.18:8000',
});

export default api;

export const API_URL = 'http://192.168.1.18:8000';
