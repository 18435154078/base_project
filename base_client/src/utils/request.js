import axios from "axios";
import { useUserStore } from "@/store/user";
import router from "@/router";

const request = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL,
  timeout: 5000,
});

// 请求拦截：自动带Token
request.interceptors.request.use((config) => {
  const userStore = useUserStore();
  if (userStore.token) {
    config.headers.Authorization = `Bearer ${userStore.token}`;
  }
  return config;
});

// 响应拦截器：处理令牌过期
request.interceptors.response.use(
  (res) => {
    return res.data;
  },
  async (err) => {
    const originalRequest = err.config;
    // 401且未重试过
    if (err.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;
      try {
        // 调用刷新令牌接口
        const res = await axios.post("/api/refresh-token");
        const userStore = useUserStore();
        userStore.token = res.data.access_token;
        sessionStorage.setItem("access_token", res.data.access_token);
        // 重试原请求
        originalRequest.headers.Authorization = `Bearer ${res.data.access_token}`;
        return api(originalRequest);
      } catch (refreshErr) {
        // 刷新失败→强制登出
        const userStore = useUserStore();
        userStore.logout();
        return Promise.reject(refreshErr);
      }
    }
    return Promise.reject(err);
  },
);

export default request;
