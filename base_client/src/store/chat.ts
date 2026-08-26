import { defineStore } from "pinia";

export interface ChatMessage {
  id: number;
  role: "user" | "assistant";
  content: string;
  thinking?: string;
  user_id?: number;
  session_id?: number;
}

export interface ChatSessionItem {
  id: number;
  title: string;
  created_at?: string;
}

type SessionId = string | number;

export const useChatStore = defineStore("chat", {
  state: () => ({
    currentSessionId: null as SessionId | null, // 存储当前会话ID（数字类型）
    sessionList: [] as ChatSessionItem[], // 会话列表（包含id和名称等基本信息）
    sessionMessages: {} as Record<string, ChatMessage[]>, // 会话消息映射
    isAiTyping: false,
  }),
  actions: {
    // 设置当前会话ID并同步到localStorage
    setCurrentSessionId(sessionId: SessionId | null) {
      this.currentSessionId = sessionId;
      // 实时同步到localStorage，支持刷新恢复
      if (sessionId !== null) {
        localStorage.setItem("lastActiveSession", String(sessionId));
      } else {
        localStorage.removeItem("lastActiveSession");
      }
      if (sessionId !== null && !this.sessionMessages[String(sessionId)]) {
        this.sessionMessages[String(sessionId)] = [];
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
    appendMessage(msg: ChatMessage) {
      if (!this.currentSessionId) return;
      // 内存中追加消息，无任何本地持久化
      this.sessionMessages[String(this.currentSessionId)].push(msg);
    },
    /**
     * 获取当前会话的所有消息（纯内存读取）
     */
    getCurrentMessages(currentSessionId: SessionId | null = null) {
      const sid = currentSessionId ?? this.currentSessionId;
      return sid === null
        ? []
        : this.sessionMessages[String(currentSessionId)] || [];
    },
    /**
     * 更新当前会话的AI消息（流式打字机用）
     */
    updateAiMessage(msgId: number, content: string) {
      if (!this.currentSessionId) return;
      const messages = this.sessionMessages[String(this.currentSessionId)];
      const index = messages.findIndex((item) => item.id === msgId);
      if (index !== -1) {
        messages[index].content = content;
      }
    },

    /**
     * 设置当前会话的所有消息（用于初始加载或刷新）
     */

    setSessionMessages(sessionId: SessionId, messages: ChatMessage[]) {
      this.sessionMessages[String(sessionId)] = messages;
    },

    /**
     * 清空指定会话的消息
     */
    clearSessionMessages(sessionId: SessionId) {
      if (this.sessionMessages[String(sessionId)]) {
        this.sessionMessages[String(sessionId)] = [];
      }
    },

    /**
     * 设置AI加载状态
     */
    setIsAiTyping(status: boolean) {
      this.isAiTyping = status;
    },
  },
});
