// api/session.js
import request from "@/utils/request"; // 你的axios实例（已配置baseURL和token拦截器）
import type { ApiResponse } from "@/api/auth";

export interface ChatSession {
  id: number;
  title: string;
  created_at: string;
}

/**
 * 获取当前用户的会话列表
 * @param {number} userId - 当前用户ID（后续建议后端从token解析，避免前端传参）
 * @returns {Promise<Array>} 会话列表
 */
export function getSessionList(userId: number) {
  return request<ApiResponse<ChatSession[]>>({
    url: "/api/session/list",
    method: "get",
    params: { user_id: userId },
  });
}

/**
 * 创建新会话
 * @param {number} userId - 当前用户ID
 * @param {string} title - 会话标题（可选，默认"新对话"）
 * @returns {Promise<Object>} 创建的会话信息
 */
export function createSession(userId: number, title = "新对话") {
  return request<ApiResponse<ChatSession>>({
    url: "/api/session/add",
    method: "post",
    data: { user_id: userId, title: title },
  });
}

/**
 * 删除会话（软删除）
 * @param {string} sessionId - 目标会话ID
 * @param {string} userId - 当前用户ID
 * @returns {Promise<Object>} 删除结果
 */
export function deleteSession(sessionId: string, userId: string) {
  return request({
    url: `/api/session/delete/${sessionId}`,
    method: "delete",
    params: { user_id: userId },
  }) as unknown as Promise<ApiResponse<string>>;
}

// 验证会话是否存在（id不存在，不属于此用户）
export function checkSession(sessionId: string | number, userId: number) {
  return request({
    url: `/api/session/check/${sessionId}`,
    method: "get",
    params: { user_id: userId },
  }) as unknown as Promise<boolean>;
}
