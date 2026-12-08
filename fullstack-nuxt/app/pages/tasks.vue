<template>
  <div class="page">
    <h1>任务管理</h1>
    <p class="hint">
      Nuxt3 对接 FastAPI 真实接口：列表 / 新建 / 改状态 / 删除（数据来自
      <code>task-api</code> 的 PostgreSQL）
    </p>

    <!-- 后端健康检查 -->
    <p class="health" :class="{ ok: healthOk === true, bad: healthOk === false }">
      {{ healthText }}
    </p>

    <!-- 新建任务 -->
    <form class="create" @submit.prevent="handleCreate">
      <input v-model.trim="form.title" placeholder="任务标题（必填）" maxlength="200" />
      <input v-model.trim="tagInput" placeholder="标签，逗号分隔，如：工作,紧急" />
      <input v-model="form.due_at" type="date" />
      <button type="submit" :disabled="submitting">{{ submitting ? '提交中…' : '新建任务' }}</button>
    </form>
    <p v-if="actionError" class="error">⚠ {{ actionError }}</p>

    <!-- 状态区 -->
    <p v-if="pending" class="muted">加载中…</p>
    <p v-else-if="error" class="error">加载失败：{{ errMessage(error) }}</p>
    <p v-else-if="tasks.length === 0" class="muted">还没有任务，先建一个吧。</p>

    <!-- 任务列表 -->
    <ul v-else class="list">
      <li v-for="task in tasks" :key="task.id" class="item">
        <div class="main">
          <span class="title" :class="{ done: task.status === 'done' }">{{ task.title }}</span>
          <span v-for="tag in task.tags" :key="tag" class="tag">{{ tag }}</span>
        </div>
        <div class="meta">
          <span v-if="task.due_at" class="due">截止 {{ formatDate(task.due_at) }}</span>
          <button
            class="status"
            :class="task.status"
            :disabled="acting === task.id"
            @click="handleStatus(task)"
          >
            {{ STATUS_LABEL[task.status] }} →
            {{ STATUS_LABEL[NEXT_STATUS[task.status]] }}
          </button>
          <button class="del" :disabled="acting === task.id" @click="handleDelete(task)">
            删除
          </button>
        </div>
      </li>
    </ul>
  </div>
</template>

<script setup lang="ts">
import { NEXT_STATUS, STATUS_LABEL, type Task, type TaskStatus } from '~/types/task'

const {
  tasks,
  pending,
  error,
  createTask,
  updateTask,
  deleteTask,
  errMessage
} = useTasks()

// —— 表单 ——
const form = reactive({ title: '', due_at: '' as string | null })
const tagInput = ref('')
const submitting = ref(false)
const acting = ref<number | null>(null)
const actionError = ref('')

async function handleCreate() {
  if (!form.title) return
  actionError.value = ''
  submitting.value = true
  try {
    await createTask({
      title: form.title,
      due_at: form.due_at ? new Date(form.due_at).toISOString() : null,
      tag_names: tagInput.value
        .split(/[,，]/)
        .map((s) => s.trim())
        .filter(Boolean)
    })
    form.title = ''
    form.due_at = null
    tagInput.value = ''
  } catch (e) {
    actionError.value = errMessage(e)
  } finally {
    submitting.value = false
  }
}

async function handleStatus(task: Task) {
  actionError.value = ''
  acting.value = task.id
  try {
    // PATCH 只传要改的字段（对应后端 TaskUpdate 的 exclude_unset）
    await updateTask(task.id, { status: NEXT_STATUS[task.status] as TaskStatus })
  } catch (e) {
    actionError.value = errMessage(e)
  } finally {
    acting.value = null
  }
}

async function handleDelete(task: Task) {
  actionError.value = ''
  acting.value = task.id
  try {
    await deleteTask(task.id)
  } catch (e) {
    actionError.value = errMessage(e)
  } finally {
    acting.value = null
  }
}

// —— 健康检查：顺带验证代理是否通 ——
const healthOk = ref<boolean | null>(null)
const healthText = computed(() =>
  healthOk.value === null ? '正在检查后端连接…' : healthOk.value ? '✅ 后端连接正常' : '❌ 后端连接失败'
)
onMounted(async () => {
  try {
    await $fetch('/api/health')
    healthOk.value = true
  } catch {
    healthOk.value = false
  }
})

function formatDate(iso: string): string {
  return new Date(iso).toLocaleDateString('zh-CN')
}
</script>

<style scoped>
.page {
  max-width: 720px;
  margin: 0 auto;
  padding: 2rem;
  font-family: system-ui, sans-serif;
}
.hint {
  color: #666;
}
.health.ok {
  color: #2e7d32;
}
.health.bad,
.error {
  color: #c62828;
}
.muted {
  color: #999;
}
.create {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
  margin: 1rem 0;
}
.create input {
  padding: 6px 10px;
  border: 1px solid #ccc;
  border-radius: 6px;
}
.create button {
  padding: 6px 14px;
  border: none;
  border-radius: 6px;
  background: #1976d2;
  color: #fff;
  cursor: pointer;
}
.create button:disabled {
  opacity: 0.6;
  cursor: default;
}
.list {
  list-style: none;
  padding: 0;
  margin: 1rem 0;
}
.item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  padding: 10px 12px;
  border: 1px solid #e0e0e0;
  border-radius: 8px;
  margin-bottom: 8px;
}
.main {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}
.title.done {
  text-decoration: line-through;
  color: #999;
}
.tag {
  font-size: 12px;
  background: #eef3fb;
  color: #1976d2;
  padding: 2px 8px;
  border-radius: 10px;
}
.meta {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-shrink: 0;
}
.due {
  font-size: 12px;
  color: #999;
}
.status {
  font-size: 12px;
  padding: 4px 10px;
  border: 1px solid #ccc;
  border-radius: 12px;
  background: #fff;
  cursor: pointer;
}
.status.todo {
  border-color: #f9a825;
  color: #f9a825;
}
.status.doing {
  border-color: #1976d2;
  color: #1976d2;
}
.status.done {
  border-color: #2e7d32;
  color: #2e7d32;
}
.del {
  font-size: 12px;
  padding: 4px 10px;
  border: 1px solid #c62828;
  border-radius: 12px;
  background: #fff;
  color: #c62828;
  cursor: pointer;
}
</style>
