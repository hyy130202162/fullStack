import type { Task, TaskCreate, TaskUpdate } from '~/types/task'

// 封装任务 API：页面只管调用，不直接写 $fetch 细节
// 开发时走 devServer.proxy 把 /api 转发到 FastAPI（见 nuxt.config.ts）
export function useTasks() {
  // server: false → 只在浏览器端请求（SSR 阶段没有 dev 代理可用）
  const {
    data: tasks,
    pending,
    error,
    refresh
  } = useFetch<Task[]>('/api/tasks', {
    server: false,
    default: () => []
  })

  /** 统一从 FastAPI 的错误响应里提取人类可读信息 */
  function errMessage(e: unknown): string {
    const err = e as { data?: { detail?: unknown }; message?: string }
    const detail = err?.data?.detail
    if (typeof detail === 'string') return detail
    if (Array.isArray(detail)) {
      // Pydantic 422 校验错误：[{ loc, msg }, ...]
      return detail.map((d) => d.msg).join('；')
    }
    return err?.message ?? '请求失败'
  }

  async function createTask(input: TaskCreate): Promise<void> {
    await $fetch<Task>('/api/tasks', { method: 'POST', body: input })
    await refresh()
  }

  async function updateTask(id: number, patch: TaskUpdate): Promise<void> {
    await $fetch<Task>(`/api/tasks/${id}`, { method: 'PATCH', body: patch })
    await refresh()
  }

  async function deleteTask(id: number): Promise<void> {
    await $fetch(`/api/tasks/${id}`, { method: 'DELETE' })
    await refresh()
  }

  return { tasks, pending, error, refresh, createTask, updateTask, deleteTask, errMessage }
}
