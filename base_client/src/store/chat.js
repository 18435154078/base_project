import { defineStore } from "pinia";

export const useChatStore = defineStore("chat", {
  state: () => ({
    currentSessionId: null, // 存储当前会话ID（数字类型）
    sessionList: [], // 会话列表（包含id和名称等基本信息）
    sessionMessages: {}, // 会话消息映射
    isAiTyping: false,
  }),
  actions: {
    // 设置当前会话ID并同步到localStorage
    setCurrentSessionId(sessionId) {
      this.currentSessionId = sessionId;
      // 实时同步到localStorage，支持刷新恢复
      if (sessionId !== null) {
        localStorage.setItem("lastActiveSession", sessionId);
      } else {
        localStorage.removeItem("lastActiveSession");
      }
      if (!this.sessionMessages[sessionId]) {
        this.sessionMessages[sessionId] = [];
      }
    },
    // 从localStorage恢复会话ID
    restoreLastSession() {
      const savedId = localStorage.getItem("lastActiveSession");
      if (savedId) {
        this.currentSessionId = Number(savedId);
      }
    },
    /**
     * 追加消息到当前会话（核心存储方法）
     * @param {Object} msg 消息对象 {role, content, id}
     */
    appendMessage(msg) {
      if (!this.currentSessionId) return;
      // 内存中追加消息，无任何本地持久化
      this.sessionMessages[this.currentSessionId].push(msg);
    },
    /**
     * 获取当前会话的所有消息（纯内存读取）
     */
    getCurrentMessages(currentSessionId = this.currentSessionId) {
      return this.sessionMessages[currentSessionId] || [];
    },
    /**
     * 更新当前会话的AI消息（流式打字机用）
     */
    updateAiMessage(msgId, content) {
      if (!this.currentSessionId) return;
      const messages = this.sessionMessages[this.currentSessionId];
      const index = messages.findIndex((item) => item.id === msgId);
      if (index !== -1) {
        messages[index].content = content;
      }
    },

    /**
     * 设置当前会话的所有消息（用于初始加载或刷新）
     */

    setSessionMessages(sessionId, messages) {
      this.sessionMessages[sessionId] = messages;
    },

    /**
     * 清空指定会话的消息
     */
    clearSessionMessages(sessionId) {
      if (this.sessionMessages[sessionId]) {
        this.sessionMessages[sessionId] = [];
      }
    },

    /**
     * 设置AI加载状态
     */
    setIsAiTyping(status) {
      this.isAiTyping = status;
    },
  },
});
