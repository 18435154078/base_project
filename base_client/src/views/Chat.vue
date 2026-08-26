<template>
  <div class="chat-container">
    <!-- 左侧会话列表（完全保留你的原有代码） -->
    <div class="chat-sidebar">
      <div class="sidebar-header">
        <button
          class="new-chat-btn"
          @click="handleCreateSession"
          :disabled="loading">
          {{ loading ? "创建中..." : "+ 新建对话" }}
        </button>
      </div>
      <div class="session-list">
        <div
          v-for="session in chatStore.sessionList"
          :key="session.id"
          class="session-item"
          :class="{ active: session.id === Number(chatStore.currentSessionId) }"
          @click="switchSession(String(session.id))">
          <div class="session-title">{{ session.title }}</div>
          <button
            class="delete-btn"
            @click.stop="handleDeleteSession(String(session.id))"
            title="删除会话">
            ×
          </button>
        </div>
        <div v-if="loadingList" class="tip">加载中...</div>
        <div
          v-if="!loadingList && chatStore.sessionList.length === 0"
          class="tip">
          暂无会话
        </div>
      </div>
    </div>

    <!-- 右侧主内容区 -->
    <div class="chat-main">
      <div class="content-wrapper" ref="scrollWrap" @scroll="handleScroll">
        <div class="session-header">
          <h2>标题</h2>
        </div>
        <div class="content-body">
          <WelcomePage
            v-if="!chatStore.currentSessionId"
            @send="handleSuggestionClick" />
          <!-- 仅新增：传递消息列表和加载状态 -->
          <SessionPage
            v-else
            :session-id="chatStore.currentSessionId"
            :msg-list="msgList"
            :is-ai-typing="isAiTyping" />
        </div>
      </div>

      <!-- 🔥 豆包原版输入框（1:1还原+自动高度textarea） -->
      <div class="input-footer">
        <div class="input-container">
          <!-- 1. 顶部功能按钮（和截图顺序/样式完全一致） -->
          <div class="action-buttons">
            <button class="action-btn">+</button>
            <button class="action-btn">快速</button>
            <button class="action-btn">图片生成</button>
            <button class="action-btn">编程</button>
            <button class="action-btn">帮我写作</button>
            <button class="action-btn">PPT生成</button>
            <button class="action-btn">视频生成</button>
            <button class="action-btn">更多</button>
          </div>

          <!-- 2. 输入框主体（textarea+发送按钮，和截图结构一致） -->
          <div class="input-wrapper">
            <!-- 左下角圆形发送按钮 -->
            <button
              class="send-btn"
              @click="handleSendMessage"
              :disabled="!inputText.trim() || isAiTyping">
              ➤
            </button>
            <!-- 自动高度textarea -->
            <textarea
              ref="textareaRef"
              v-model="inputText"
              placeholder="发消息..."
              rows="1"
              @input="autoResize"
              @keydown.ctrl.enter="handleSendMessage"></textarea>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
  import { ref, watch, onMounted, nextTick } from "vue";
  import { useRoute, useRouter } from "vue-router";
  import { useChatStore } from "@/store/chat";
  import { useUserStore } from "@/store/user";
  import {
    getSessionList,
    createSession,
    deleteSession,
    checkSession,
  } from "@/api/session";
  import { chatStream } from "@/api/chat";
  import { getMessageList } from "@/api/message";
  import WelcomePage from "@/components/chat/WelcomePage.vue";
  import SessionPage from "@/components/chat/SessionPage.vue";
  import type { ChatMessage } from "@/store/chat";
  import type { ChatSession } from "@/api/session";

  const route = useRoute();
  const router = useRouter();
  const chatStore = useChatStore();
  const userStore = useUserStore();

  // 状态管理
  const loading = ref<boolean>(false);
  const loadingList = ref<boolean>(false);
  const inputText = ref<string>("");
  const textareaRef = ref<HTMLTextAreaElement | null>(null);

  // 对话状态
  const msgList = ref<ChatMessage[]>([]);
  const isAiTyping = ref(false);

  // 滚动容器ref
  const scrollWrap = ref<HTMLDivElement | null>(null);
  // 自动滚动开关：true=流式自动触底；false=用户上滑锁定，不再自动滚
  const isAutoScroll = ref(true);

  // 标记：是否已经输出过文字
  const hasShowText = ref(false);

  // 监听路由参数变化，同步当前会话ID
  watch(
    () => route.params.session_id,
    (newId) => {
      if (typeof newId === "string") {
        chatStore.setCurrentSessionId(newId);
      } else {
        chatStore.setCurrentSessionId(null);
      }
      msgList.value = [];
    },
    { immediate: true },
  );

  // 页面加载
  onMounted(() => {
    nextTick(() => {
      fetchSessionList();
      autoResize();
      scrollToBottom();
    });
  });

  /**
   * textarea自动高度调整
   */
  function autoResize() {
    const el = textareaRef.value;
    if (!el) return;
    el.style.height = "auto";
    el.style.height = `${el.scrollHeight}px`;
    if (el.scrollHeight > 200) {
      el.style.overflowY = "auto";
    } else {
      el.style.overflowY = "hidden";
    }
  }

  /**
   * 获取会话列表
   */
  async function fetchSessionList() {
    if (!userStore.userinfo?.id) {
      console.error("未获取到当前用户ID，请先登录");
      return;
    }
    loadingList.value = true;
    try {
      const res = await getSessionList(userStore.userinfo.id);
      const raw = route.params.session_id;
      const session_id: string | null = Array.isArray(raw)
        ? (raw[0] ?? null)
        : raw;
      chatStore.sessionList = res.data || res;
      const isValidSession = await validateSession(
        session_id,
        userStore.userinfo.id,
      );
      if (isValidSession) {
        switchSession(session_id);
      } else {
        chatStore.setCurrentSessionId(null);
        router.replace("/chat");
      }
    } catch (error) {
      console.error("获取会话列表失败:", error);
    } finally {
      loadingList.value = false;
    }
  }

  /**
   * 新建会话
   */
  async function handleCreateSession() {
    if (!userStore.userinfo?.id) return;
    loading.value = true;
    try {
      const res = await createSession(userStore.userinfo.id);
      if (!res?.data || !res.data.id) throw new Error("会话数据异常");
      await fetchSessionList();
      switchSession(String(res.data.id));
    } catch (error) {
      console.error("创建会话失败:", error);
      alert("创建会话失败，请重试");
    } finally {
      loading.value = false;
    }
  }

  /**
   * 删除会话
   */
  async function handleDeleteSession(sessionId: string) {
    const confirmDelete = confirm("确定删除该会话？");
    if (!confirmDelete) return;
    if (!userStore.userinfo?.id) return;
    try {
      await deleteSession(sessionId, userStore.userinfo.id);
      await fetchSessionList();
      if (chatStore.currentSessionId === sessionId) {
        router.push("/chat");
      }
      alert("会话删除成功！");
    } catch (error) {
      console.error("删除会话失败:", error);
      alert("删除会话失败，请重试");
    }
  }

  /**
   * 切换会话
   */
  async function switchSession(sessionId: string) {
    await router.push(`/chat/${sessionId}`);
    chatStore.setCurrentSessionId(sessionId);
    msgList.value = chatStore.getCurrentMessages(sessionId);
    console.log("切换会话，加载消息列表:", msgList.value, msgList.value.length);
    if (msgList.value.length == 0) {
      const { data } = await getMessageList(sessionId);
      msgList.value = data;
      chatStore.setSessionMessages(sessionId, data);
    }
    scrollToBottom();
  }

  /**
   * 验证会话ID
   */
  async function validateSession(sessionId: string, userId: number) {
    if (!sessionId || isNaN(Number(sessionId))) return false;
    try {
      await checkSession(sessionId, userId);
      return true;
    } catch (error) {
      console.warn("会话验证失败:", error);
      return false;
    }
  }

  // 快捷提问
  function handleSuggestionClick(text: string) {
    inputText.value = text;
    handleSendMessage();
  }

  // 发送消息入口
  async function handleSendMessage() {
    const text = inputText.value.trim();
    if (!text || isAiTyping.value) return;

    if (!chatStore.currentSessionId) {
      try {
        const { data: newSession } = await createSession(userStore.userinfo.id);
        await fetchSessionList();
        switchSession(String(newSession.id));
        nextTick(() => {
          pushUserMessage(text);
        });
      } catch (err) {
        console.error(err);
      }
      return;
    }

    pushUserMessage(text);
  }

  // SSE流式处理核心（修复DONE逻辑、恢复异常捕获）
  async function pushUserMessage(text: string) {
    const sessionId = chatStore.currentSessionId || "default_session";
    // 用户消息入队
    msgList.value.push({
      id: Date.now(),
      role: "user",
      content: text,
    });
    scrollToBottom();

    // AI空消息初始化（带reason_content）
    const aiMsgId = Date.now() + 1;
    msgList.value.push({
      id: aiMsgId,
      role: "assistant",
      content: "",
      thinking: "",
    });

    inputText.value = "";
    autoResize();
    isAiTyping.value = true;

    let chunkBuffer = "";

    try {
      const response = await chatStream(text, String(sessionId));
      if (!response.ok) throw new Error(`请求失败，状态码：${response.status}`);
      if (!response.body) {
        throw new Error("响应body为空，无法读取流");
      }
      const reader = response.body.getReader();
      const decoder = new TextDecoder("utf-8");

      while (true) {
        const { done, value } = await reader.read();
        // 流读取完毕兜底关闭loading
        if (done) {
          isAiTyping.value = false;
          break;
        }

        chunkBuffer += decoder.decode(value, { stream: true });
        const messages = chunkBuffer.split("\n\n");
        chunkBuffer = messages.pop() || "";

        for (const msg of messages) {
          if (!msg.trim()) continue;

          let eventType = "";
          let dataStr = "";
          const lines = msg.split("\n");
          for (const line of lines) {
            if (line.startsWith("event: "))
              eventType = line.replace("event: ", "").trim();
            if (line.startsWith("data: "))
              dataStr = line.replace("data: ", "").trim();
          }

          // 收到结束标识，关闭loading，只跳过本条数据，不终止循环
          if (dataStr === "[DONE]") {
            isAiTyping.value = false;
            continue;
          }
          if (!dataStr) continue;

          const parsed = JSON.parse(dataStr);
          const aiMsg = msgList.value.find((m) => m.id === aiMsgId);
          if (!aiMsg) continue;

          // 先流式输出思考thinking，思考结束后输出正文content
          switch (eventType) {
            case "THINK_DELTA":
              aiMsg.thinking += parsed.think;
              break;
            case "CHUNK_DELTA":
              aiMsg.content += parsed.content;
              break;
            case "ERROR":
              aiMsg.content += parsed.error;
              break;
          }
          if (!hasShowText.value) {
            hasShowText.value = true;
            isAiTyping.value = false;
          }
          scrollToBottom();
        }
      }
    } catch (error) {
      console.error("流处理失败:", error);
      msgList.value = msgList.value.filter((msg) => msg.id !== aiMsgId);
      isAiTyping.value = false;
      alert("消息发送失败，请重试");
    }
  }
  // 容器滚动事件
  function handleScroll() {
    const wrap = scrollWrap.value;
    if (!wrap) return;
    // 可视高度 + 已滚动距离 ≥ 总高度-10px → 处于底部区域，开启自动滚动
    const reachBottom =
      wrap.scrollTop + wrap.clientHeight >= wrap.scrollHeight - 10;
    isAutoScroll.value = reachBottom;
  }

  // 封装滚底：只有开关打开才滚动
  function scrollToBottom() {
    if (!isAutoScroll.value) return;
    nextTick(() => {
      if (scrollWrap.value) {
        scrollWrap.value.scrollTop = scrollWrap.value.scrollHeight;
      }
    });
  }
</script>

<style scoped>
  /* ========== 你的所有样式，完全100%保留，无任何修改 ========== */
  .chat-container {
    display: flex;
    height: 100vh;
    background: #ffffff;
    overflow: hidden;
  }

  .chat-sidebar {
    width: 260px;
    background: #f7f8fa;
    border-right: 1px solid #eef1f5;
    display: flex;
    flex-direction: column;
    padding: 16px;
  }

  .new-chat-btn {
    width: 100%;
    padding: 10px;
    background: #1677ff;
    color: #fff;
    border: none;
    border-radius: 6px;
    cursor: pointer;
    margin-bottom: 16px;
  }

  .new-chat-btn:disabled {
    background: #91d5ff;
    cursor: not-allowed;
  }

  .session-list {
    flex: 1;
    overflow-y: auto;
  }

  .session-item {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 12px;
    border-radius: 6px;
    margin-bottom: 8px;
    cursor: pointer;
    background: #fafafa;
  }

  .session-item:hover {
    background: #f0f5ff;
  }

  .session-item.active {
    background: #e6f4ff;
    border: 1px solid #91d5ff;
  }

  .session-title {
    font-size: 14px;
    color: #333;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }

  .delete-btn {
    border: none;
    background: none;
    color: #999;
    cursor: pointer;
    font-size: 16px;
  }

  .delete-btn:hover {
    color: #ff4d4f;
  }

  .tip {
    text-align: center;
    color: #999;
    font-size: 14px;
    padding: 20px 0;
  }

  .chat-main {
    flex: 1;
    display: flex;
    flex-direction: column;
    min-height: 100vh;
  }

  .content-wrapper {
    flex: 1;
    position: relative;
    height: 100%;
    overflow-y: auto;
    box-sizing: border-box;
  }
  .session-header {
    padding: 16px;
    position: sticky;
    top: 0;
    background: #ffffff;
    border-bottom: 1px solid #e5e7eb;
    z-index: 3;
  }
  .session-header h2 {
    margin: 0;
    font-size: 18px;
    text-align: center;
    color: #1a1a1a;
  }
  .content-body {
    width: 100%;
    max-width: 900px;
    margin: 0 auto;
  }

  .input-footer {
    padding: 0 24px 16px;
    box-sizing: border-box;
    background: #ffffff;
  }

  .input-container {
    position: relative;
    max-width: 900px;
    margin: 0 auto;
    display: flex;
    flex-direction: column;
    gap: 12px;
  }

  .action-buttons {
    position: absolute;
    bottom: 8px;
    display: flex;
    gap: 8px;
    overflow-x: auto;
    padding-bottom: 4px;
    z-index: 2;
    left: 20px;
  }

  .action-btn {
    padding: 6px 14px;
    border: none;
    background: #f5f5f5;
    border-radius: 16px;
    font-size: 13px;
    color: #374151;
    cursor: pointer;
    transition: background 0.2s;
    white-space: nowrap;
  }

  .action-btn:hover {
    background: #e5e7eb;
  }

  .input-wrapper {
    position: relative;
    border-radius: 24px;
    padding: 12px 16px;
    display: flex;
    align-items: flex-end;
    border-radius: 10px;
    box-shadow: 0 0 4px #d2d8e0;
    border: 1px solid #e5e7eb;
  }

  .send-btn {
    position: absolute;
    right: 16px;
    bottom: 12px;
    width: 36px;
    height: 36px;
    border-radius: 50%;
    border: none;
    background: #1677ff;
    color: #fff;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 14px;
    transition: background 0.2s;
  }

  .send-btn:disabled {
    background: #ccc;
    cursor: not-allowed;
  }

  .send-btn:hover:not(:disabled) {
    background: #0f5cb7;
  }

  .input-wrapper textarea {
    flex: 1;
    border: none;
    outline: none;
    background: transparent;
    font-size: 16px;
    line-height: 1.3;
    color: #1a1a1a;
    resize: none;
    min-height: 24px;
    max-height: 200px;
    margin-bottom: 36px;
    line-height: 1.5;
  }

  .input-wrapper:focus-within {
    box-shadow: 0 0 0 1px #1677ff;
    border-color: #1677ff;
  }

  ::-webkit-scrollbar {
    width: 6px;
    height: 6px;
  }
  ::-webkit-scrollbar-thumb {
    background: #ddd;
    border-radius: 3px;
  }
  ::-webkit-scrollbar-thumb:hover {
    background: #bbb;
  }
</style>
