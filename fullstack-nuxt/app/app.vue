<template>
  <div>
    <nav class="nav">
      <NuxtLink to="/" class="brand">全栈练习</NuxtLink>
      <NuxtLink to="/">TS 练习</NuxtLink>
      <NuxtLink to="/tasks">任务管理</NuxtLink>
    </nav>
    <NuxtPage />
  </div>
</template>

<style scoped>
.nav {
  display: flex;
  gap: 16px;
  align-items: center;
  padding: 12px 2rem;
  border-bottom: 1px solid #e0e0e0;
  font-family: system-ui, sans-serif;
}
.nav a {
  color: #1976d2;
  text-decoration: none;
}
.nav a.router-link-active {
  font-weight: 600;
  text-decoration: underline;
}
.brand {
  font-weight: 700;
  margin-right: auto;
}
</style>
