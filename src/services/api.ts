
import axios from 'axios';

const api = axios.create({
  // Endereço para conexão com o backend no emulador Android
  baseURL: 'http://10.0.2.2:8000',
});

export default api;

export const API_URL = 'http://10.0.2.2:8000';
