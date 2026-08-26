<template>
  <div class="session-page">
    <div class="message-list" ref="messageListRef" @scroll="handleScroll">
      <div
        v-for="msg in msgList"
        :key="msg.id"
        class="message-item"
        :class="{ user: msg.role === 'user', ai: msg.role === 'assistant' }">
        <div class="message-bubble">
          <!-- ✅ 新增：AI深度思考折叠区域 -->
          <div
            v-if="msg.role === 'assistant' && msg.thinking"
            class="think-box">
            <details open>
              <summary class="think-title">深度思考</summary>
              <div class="think-content">{{ msg.thinking }}</div>
            </details>
          </div>

          <!-- AI 打字动画 -->
          <template
            v-if="msg.role === 'assistant' && !msg.content && isAiTyping">
            <div class="typing-indicator">
              <span class="dot"></span>
              <span class="dot"></span>
              <span class="dot"></span>
            </div>
          </template>

          <!-- Markdown 渲染区 + 事件委托（折叠/复制） -->
          <template v-else>
            <div
              class="markdown-body"
              v-html="renderMarkdown(msg.content)"
              @click="handleCodeClick"></div>
          </template>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
  import { ref, watch, nextTick } from "vue";
  import { Marked } from "marked";
  import hljs from "highlight.js";
  import { markedHighlight } from "marked-highlight";
  import DOMPurify from "dompurify";
  // 豆包同款浅色代码主题
  import "highlight.js/styles/github.css";

  interface Message {
    id: number;
    role: "user" | "assistant";
    content: string;
    thinking?: string;
  }

  const props = withDefaults(
    defineProps<{
      sessionId?: string | number;
      msgList?: Message[];
      isAiTyping?: boolean;
    }>(),
    { msgList: () => [], isAiTyping: false },
  );

  const messageListRef = ref<HTMLElement | null>(null);
  const isUserScrollingUp = ref(false);
  // 缓存代码块折叠状态（解决流式更新 DOM 后状态丢失）
  const codeFoldCache = new Map();

  // 1. 初始化高亮 & 语言别名
  hljs.highlightAll();
  hljs.registerAliases("js", { languageName: "javascript" });
  hljs.registerAliases("ts", { languageName: "typescript" });
  hljs.registerAliases("py", { languageName: "python" });
  hljs.registerAliases("go", { languageName: "go" });

  // 2. Marked 基础配置
  // 实例化marked，挂载高亮插件
  const markedInstance = new Marked(
    markedHighlight({
      langPrefix: "hljs language-",
      highlight(code: string, lang: string | undefined) {
        const language = lang && hljs.getLanguage(lang) ? lang : "plaintext";
        return hljs.highlight(code, { language }).value;
      },
    }),
    {
      gfm: true,
      breaks: true,
      pedantic: false,
    },
  );
  // 3. 核心：解析 MD + 生成【可折叠代码块完整结构】（字符串拼接方式，无节点循环引用）
  const renderMarkdown = (content: string): string => {
    if (!content) return "";

    // 1. 先把 Markdown 解析成 HTML 字符串
    let rawHtml = markedInstance.parse(content) as string;

    // 2. 把 HTML 字符串放到临时 div 里，方便操作
    const tempDiv = document.createElement("div");
    tempDiv.innerHTML = rawHtml;

    // 3. 遍历所有代码块，直接用字符串拼接替换，不做节点移动
    const preList = tempDiv.querySelectorAll("pre");
    preList.forEach((pre, index) => {
      const code = pre.querySelector("code");
      if (!code) return;

      // 提取语言名称
      const langClass = Array.from(code.classList).find((cls) =>
        cls.startsWith("language-"),
      );
      const langName = langClass ? langClass.replace("language-", "") : "code";

      // 唯一标识：用于读取折叠缓存
      const codeKey = `${content.slice(0, 30)}_${index}`;
      const isFolded = codeFoldCache.get(codeKey) || false;

      // ========== 关键：直接生成完整的代码块 HTML 字符串 ==========
      const codeHtml = `
      <div class="code-wrapper ${isFolded ? "folded" : ""}">
        <div class="code-header" data-code-key="${codeKey}">
          <span class="code-lang">${langName}</span>
          <div class="code-actions">
            <span class="copy-btn">复制</span>
            <span class="fold-btn">${isFolded ? "展开" : "收起"}</span>
          </div>
        </div>
        <div class="code-body">
          ${pre.outerHTML}
        </div>
      </div>
    `;

      // 直接用新的 HTML 字符串替换原来的 pre，完全避开节点移动
      pre.outerHTML = codeHtml;
    });

    rawHtml = tempDiv.innerHTML;

    // 4. DOMPurify 配置
    const purifyConfig = {
      ADD_ATTR: ["class", "data-code-key"],
      ADD_CLASSES: {
        "*": [
          "hljs",
          /^language-/,
          /^hljs-/,
          "code-wrapper",
          "code-header",
          "code-body",
          "code-lang",
          "code-actions",
          "copy-btn",
          "fold-btn",
          "folded",
        ],
      },
    };
    return DOMPurify.sanitize(rawHtml, purifyConfig);
  };
  // 4. 事件委托：统一处理 复制 / 收起展开
  const handleCodeClick = async (event: MouseEvent) => {
    const target = event.target as HTMLElement;
    if (!(target instanceof HTMLElement)) return;
    const codeWrapper = target.closest(".code-wrapper");
    if (!codeWrapper) return;

    const codeKey =
      codeWrapper.querySelector<HTMLElement>(".code-header")?.dataset.codeKey;
    if (!codeKey) return;

    // 👉 折叠/展开 逻辑
    if (target.classList.contains("fold-btn")) {
      const isFolded = codeWrapper.classList.toggle("folded");
      target.innerText = isFolded ? "展开" : "收起";
      // 更新缓存
      codeFoldCache.set(codeKey, isFolded);
      return;
    }

    // 👉 复制代码 逻辑
    if (target.classList.contains("copy-btn")) {
      const codeEl = codeWrapper.querySelector("code");
      const codeText = codeEl?.innerText || "";
      if (!codeText) return;

      try {
        await navigator.clipboard.writeText(codeText);
        target.innerText = "已复制";
        setTimeout(() => (target.innerText = "复制"), 1500);
      } catch (err) {
        const textarea = document.createElement("textarea");
        textarea.value = codeText;
        document.body.appendChild(textarea);
        textarea.select();
        document.execCommand("copy");
        document.body.removeChild(textarea);
        textarea.remove();
        target.innerText = "已复制";
        setTimeout(() => (target.innerText = "复制"), 1500);
      }
    }
  };

  // 5. 自动滚动逻辑（完全保留原有代码）
  const scrollToBottom = () => {
    if (isUserScrollingUp.value) return;
    nextTick(() => {
      if (messageListRef.value) {
        messageListRef.value.scrollTop = messageListRef.value.scrollHeight;
      }
    });
  };

  const handleScroll = () => {
    if (!messageListRef.value) return;
    const { scrollTop, scrollHeight, clientHeight } = messageListRef.value;
    isUserScrollingUp.value = scrollTop < scrollHeight - clientHeight - 100;
  };

  watch([() => props.msgList, () => props.isAiTyping], scrollToBottom, {
    deep: true,
    immediate: true,
  });
</script>

<style scoped>
  .session-page {
    height: 100%;
    display: flex;
    flex-direction: column;
    background: #ffffff;
  }

  .message-list {
    flex: 1;
    padding: 20px 40px;
    overflow-y: auto;
  }

  .message-item {
    display: flex;
    margin-bottom: 20px;
    gap: 12px;
  }

  .message-item.user {
    justify-content: flex-end;
    margin-left: auto;
    max-width: 50%;
  }

  .message-item.ai {
    justify-content: flex-start;
    margin-right: auto;
    width: 100%;
  }

  .message-bubble {
    padding: 12px 16px;
    font-size: 16px;
    line-height: 1.6;
    border-radius: 18px;
    min-height: 24px;
    display: flex;
    flex-direction: column;
    align-items: flex-start;
    gap: 10px;
  }

  .message-item.user .message-bubble {
    background: #f7f8fa;
    color: #333;
    border-radius: 18px 18px 4px 18px;
  }

  .message-item.ai .message-bubble {
    border-radius: 18px 18px 18px 4px;
    color: #1d2129;
    width: 100%;
  }

  /* ✅ 新增：深度思考样式 */
  .think-box {
    width: 100%;
    background: #f5f7fa;
    border-radius: 10px;
    padding: 8px 12px;
  }
  .think-title {
    cursor: pointer;
    font-size: 14px;
    color: #666;
    user-select: none;
  }
  .think-content {
    margin-top: 6px;
    font-size: 14px;
    color: #555;
    white-space: pre-wrap;
    line-height: 1.5;
  }

  /* 打字动画 */
  .typing-indicator {
    display: flex;
    gap: 4px;
    align-items: center;
    justify-content: center;
    height: 24px;
  }
  .dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: #999;
    animation: typing 1.4s infinite both;
  }
  .dot:nth-child(2) {
    animation-delay: 0.2s;
  }
  .dot:nth-child(3) {
    animation-delay: 0.4s;
  }
  @keyframes typing {
    0%,
    80%,
    100% {
      opacity: 0;
      transform: scale(0.8);
    }
    40% {
      opacity: 1;
      transform: scale(1);
    }
  }

  /* 滚动条美化 */
  ::-webkit-scrollbar {
    width: 6px;
  }
  ::-webkit-scrollbar-thumb {
    background: #ddd;
    border-radius: 3px;
  }
  ::-webkit-scrollbar-thumb:hover {
    background: #bbb;
  }

  /* ========== 通用 Markdown 样式 ========== */
  :deep(.markdown-body) {
    width: 100%;
    line-height: 1.7;
    font-size: 16px;
    overflow-wrap: break-word;
  }

  :deep(.markdown-body p) {
    margin: 8px 0;
  }
  :deep(.markdown-body p:first-child) {
    margin-top: 0;
  }
  :deep(.markdown-body p:last-child) {
    margin-bottom: 0;
  }

  :deep(.markdown-body h1) {
    font-size: 20px;
    margin: 16px 0 8px;
    font-weight: 600;
  }
  :deep(.markdown-body h2) {
    font-size: 18px;
    margin: 14px 0 8px;
    font-weight: 600;
  }
  :deep(.markdown-body h3) {
    font-size: 16px;
    margin: 12px 0 8px;
    font-weight: 600;
  }

  /* 行内代码 */
  :deep(.markdown-body :not(pre) > code) {
    background-color: #e9e9eb;
    padding: 2px 6px;
    border-radius: 4px;
    font-family: "SFMono-Regular", Consolas, monospace;
    font-size: 13px;
    color: #f53f3f;
  }

  /* 引用、列表、分割线、表格、链接 */
  :deep(.markdown-body blockquote) {
    border-left: 4px solid #c9cdd4;
    padding: 6px 12px;
    margin: 10px 0;
    color: #6e7681;
    background-color: #f2f3f5;
    border-radius: 0 6px 6px 0;
  }
  :deep(.markdown-body ul) {
    list-style: disc;
    padding-left: 20px;
    margin: 8px 0;
  }
  :deep(.markdown-body ol) {
    list-style: decimal;
    padding-left: 20px;
    margin: 8px 0;
  }
  :deep(.markdown-body li) {
    margin: 4px 0;
  }
  :deep(.markdown-body hr) {
    border: 0;
    height: 1px;
    background-color: #e5e6eb;
    margin: 16px 0;
  }
  :deep(.markdown-body table) {
    width: 100%;
    border-collapse: collapse;
    margin: 12px 0;
  }
  :deep(.markdown-body th),
  :deep(.markdown-body td) {
    border: 1px solid #e5e6eb;
    padding: 8px 12px;
    text-align: left;
  }
  :deep(.markdown-body th) {
    background-color: #f2f3f5;
    font-weight: 600;
  }
  :deep(.markdown-body a) {
    color: #1677ff;
    text-decoration: none;
  }
  :deep(.markdown-body a:hover) {
    text-decoration: underline;
  }

  /* ========== 代码块 整体容器 ========== */
  :deep(.code-wrapper) {
    margin: 12px 0;
    border-radius: 8px;
    overflow: hidden;
    background-color: #f6f8fa;
  }

  /* ========== 代码块 顶部栏（固定顶栏） ========== */
  :deep(.code-header) {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 10px 16px;
    background-color: #f0f2f5;
    border-bottom: 1px solid #e5e6eb;
    font-size: 12px;
  }
  :deep(.code-lang) {
    color: #86909c;
  }
  :deep(.code-actions) {
    display: flex;
    gap: 16px;
  }
  :deep(.copy-btn),
  :deep(.fold-btn) {
    color: #656d76;
    cursor: pointer;
    user-select: none;
  }
  :deep(.copy-btn:hover),
  :deep(.fold-btn:hover) {
    color: #1677ff;
  }

  /* ========== 代码主体（可折叠区域） ========== */
  :deep(.code-body) {
    overflow-x: auto;
    transition: all 0.2s ease;
  }
  /* 收起状态：隐藏代码主体 */
  :deep(.code-wrapper.folded .code-body) {
    display: none;
  }

  /* 原生 pre / code 样式 */
  :deep(.code-body pre) {
    padding: 14px 16px;
    margin: 0;
    background: transparent;
  }
  :deep(.code-body pre code) {
    font-family: "SFMono-Regular", Consolas, monospace;
    font-size: 13px;
    line-height: 1.5;
    color: #24292f;
  }
</style>
