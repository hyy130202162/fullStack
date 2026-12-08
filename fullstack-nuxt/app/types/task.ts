// 与后端 task-api 的 TaskOut（app/schemas/task.py）一一对齐
// 前后端类型对齐 = 联调时不靠猜字段名/类型，改字段时编译器会报错提醒两边一起改
export type TaskStatus = 'todo' | 'doing' | 'done'

export interface Task {
  id: number
  owner_id: number
  title: string
  description: string | null
  status: TaskStatus
  /** 后端返回 ISO 字符串，前端按需 new Date(due_at) 转换 */
  due_at: string | null
  created_at: string
  tags: string[]
}

// 与 TaskCreate 对齐
export interface TaskCreate {
  title: string
  description?: string | null
  due_at?: string | null
  tag_names: string[]
}

// 与 TaskUpdate 对齐（所有字段可选，传哪个改哪个）
export interface TaskUpdate {
  title?: string
  description?: string | null
  status?: TaskStatus
  due_at?: string | null
}

export const STATUS_LABEL: Record<TaskStatus, string> = {
  todo: '待办',
  doing: '进行中',
  done: '已完成'
}

/** 点击状态按钮时的下一个状态（循环流转） */
export const NEXT_STATUS: Record<TaskStatus, TaskStatus> = {
  todo: 'doing',
  doing: 'done',
  done: 'todo'
}
