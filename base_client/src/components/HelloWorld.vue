<template>
  <section class="hello">
    <h2>{{ msg }}</h2>
    <p>这个项目已配置 Vue 3 + Vite，运行命令如下：</p>
    <ul>
      <li><code>npm install</code></li>
      <li><code>npm run dev</code></li>
    </ul>
  </section>
</template>

<script setup>
  const props = defineProps({
    msg: String,
  });
</script>

<style scoped>
  .hello {
    padding: 18px;
    border-radius: 14px;
    background: #eef2ff;
    color: #3730a3;
  }

  h2 {
    margin: 0 0 12px;
  }

  p {
    margin: 0 0 8px;
  }

  code {
    display: inline-block;
    padding: 2px 6px;
    background: #e0e7ff;
    border-radius: 6px;
  }

  ul {
    margin: 8px 0 0;
    padding-left: 18px;
  }
</style>
