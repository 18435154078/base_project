<template>
  <div class="welcome-page">
    <div class="welcome-content">
      <!-- 标题 -->
      <h1 class="welcome-title">有什么我能帮你的吗？</h1>

      <!-- 快捷问题卡片（和截图完全一致） -->
      <div class="suggestion-grid">
        <button
          v-for="item in suggestions"
          :key="item"
          class="suggestion-card"
          @click="$emit('send', item)">
          {{ item }}
        </button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
  const suggestions = [
    "资讯：谷歌资深工程师开源 agent-skills 获 45.4k Star",
    "未来 5 年哪些行业可能迎来爆发？",
    "如何从零开始做跨境电商？",
    "请帮我梳理小说的情节框架",
    "资讯：黄仁勋称 AI 时代学专业不重要关键用 AI 提升能力",
    "当前哪些岗位需求旺盛？",
    "跨境电商运营的关键技巧有哪些？",
    "为我的故事提供一段不寻常的情节发展",
    "资讯：华为天才少年稚晖君接任上纬新材董事长",
  ];

  // 向父组件发送消息事件
  defineEmits<{ send: [text: string] }>();
</script>

<style scoped>
  .welcome-page {
    display: flex;
    align-items: center;
    justify-content: center;
    box-sizing: border-box;
    height: 100%;
    padding: 40px 20px;
    background: #ffffff;
  }

  .welcome-content {
    text-align: center;
    max-width: 800px;
  }

  .welcome-title {
    font-size: 28px;
    font-weight: 600;
    color: #1a1a1a;
    margin-bottom: 40px;
  }

  .suggestion-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 12px;
  }

  .suggestion-card {
    padding: 12px 16px;
    border: 1px solid #e5e7eb;
    border-radius: 8px;
    background: #f9fafb;
    color: #374151;
    font-size: 14px;
    text-align: left;
    cursor: pointer;
    transition: all 0.2s ease;
    border: none;
  }

  .suggestion-card:hover {
    background: #eff6ff;
    border-color: #bfdbfe;
    color: #1d4ed8;
  }
</style>
