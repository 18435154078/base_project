/**
 * 流式聊天接口（和你的Python接口完全匹配）
 * @param {string} message - 用户消息内容
 * @param {string|number} sessionId - 当前会话ID
 * @returns {Promise<Response>} 流式响应对象
 */
const baseURL = import.meta.env.VITE_API_BASE_URL; // 从环境变量读取API基础URL
export function chatStream(
  message: string,
  sessionId: string | number,
): Promise<Response> {
  console.log(typeof sessionId, sessionId); // 调试输出，确保sessionId类型正确
  // 用fetch封装流式请求（浏览器端处理流比axios更方便）
  return fetch(`${baseURL}/api/chat/stream`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      // 如果你的其他接口需要token，这里也加上（和session.js保持一致）
      Authorization: `Bearer ${localStorage.getItem("access_token")}`,
    },
    body: JSON.stringify({
      message: message, // 和你的Python接口req.message对应
      session_id: sessionId, // 和你的Python接口req.session_id对应
    }),
  });
}
