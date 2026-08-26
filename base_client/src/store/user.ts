// stores/user.js
import { defineStore } from "pinia";
import { login } from "@/api/auth";
import axios from "axios";

export const useUserStore = defineStore("user", {
  state: () => ({
    token: sessionStorage.getItem("access_token") || null,
    token_type: null,
    // ✅ 直接根据 token 初始化 isLogin，不用额外存储
    isLogin: !!sessionStorage.getItem("access_token") || false,
    userinfo: JSON.parse(sessionStorage.getItem("userinfo") || "null"),
  }),

  actions: {
    async login(username: string, password: string) {
      try {
        const res = await login({ username, password });

        // 修正：后端返回的是 access_token 和 username，不是 user 对象
        const { access_token, userinfo, token_type } = res.data;

        this.token = access_token;
        this.token_type = token_type;
        this.userinfo = userinfo;
        this.isLogin = true;

        // ✅ 只存 token 和 username，不存 isLogin
        sessionStorage.setItem("access_token", access_token);
        sessionStorage.setItem("token_type", token_type);
        sessionStorage.setItem("userinfo", JSON.stringify(userinfo));

        return res.data;
      } catch (err) {
        throw err;
      }
    },

    logout() {
      this.token = null;
      this.userinfo = null;
      this.isLogin = false;

      // ✅ 直接删除存储的 token 和 username，不用 setItem 存 isLogin
      sessionStorage.removeItem("access_token");
      sessionStorage.removeItem("username");

      // 调用后端登出接口（可选）
      void axios.post("/api/auth/logout");
    },
  },
});
