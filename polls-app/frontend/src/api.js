import axios from 'axios';

const envBase = import.meta.env.VITE_API_URL || '/api';

let computedBase = envBase;
if (typeof window !== 'undefined' && envBase.startsWith('http://api:5000')) {
  try {
    const url = new URL(envBase);
    computedBase = `${window.location.origin}${url.pathname}`;
  } catch (error) {
    computedBase = envBase;
  }
}

export const API_BASE = computedBase;

export const apiClient = axios.create({
  baseURL: API_BASE,
  headers: {
    'Content-Type': 'application/json'
  }
});
