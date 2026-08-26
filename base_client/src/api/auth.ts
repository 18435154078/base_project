import request from "@/utils/request";

export interface LoginRequest {
	username: string;
	password: string;
}

export interface RegisterRequest extends LoginRequest {}

export interface UserInfo {
	id: number;
	username: string;
}

export interface LoginResponse {
  access_token: string;
  token_type: string;
  userinfo: UserInfo;
}

export interface RegisterResponse {
  content: string;
  username: string;
}

export interface ApiResponse<T> {
	data: T;
	code: number;
	msg: string;
}

// 注册
export const register = (data: RegisterRequest) =>
	request<ApiResponse<RegisterResponse | null>>({
    url:"/api/auth/register",
    method: "post",
    data
  });

// 登录
export const login = (data: LoginRequest) =>
	request<ApiResponse<LoginResponse>>({
    url:"/api/auth/login", 
    method:"post", 
    data
  });

// 获取用户信息
export const getMe = () =>
	request<ApiResponse<UserInfo | null>>({url:"/api/auth/me"});
