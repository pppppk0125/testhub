---
trigger: model_decision
description: 在`.project`文件中标注为`AI后台应用`的项目中生效
---

# AI后台应用编码规则

## 技术栈

| 类别 | 技术 |
|------|------|
| 构建工具 | Vite 7.x |
| 前端框架 | React 18.x |
| 类型系统 | TypeScript 5.x |
| 桌面框架 | Electron 25.x（可选） |
| 状态管理 | Zustand（客户端）+ React Query（服务端） |
| 样式方案 | Tailwind CSS + SCSS Modules + Ant Design 5 |
| 路由 | React Router 6.x |
| HTTP 客户端 | Axios |
| 表单验证 | Zod |
| 包管理器 | pnpm（强制） |

## 目录结构

```
src/
├── components/       # 通用组件（表现层）
├── pages/            # 页面组件（表现层）
├── hooks/            # 自定义 Hooks（应用层）
├── stores/           # Zustand 状态（应用层）
├── services/         # API 服务（基础设施层）
├── types/            # 类型定义（领域层）
├── schemas/          # Zod 校验（领域层）
├── utils/            # 工具函数（基础设施层）
└── config/           # 配置常量（基础设施层）
```

## 命名规范

| 类型 | 规则 | 示例 |
|------|------|------|
| 组件文件 | PascalCase | `UserList.tsx` |
| 组件函数 | PascalCase | `function UserList() {}` |
| Hook 文件 | camelCase + use 前缀 | `useWarehouse.ts` |
| Store 文件 | camelCase + Store 后缀 | `userStore.ts` |
| 类型文件 | 功能名.types.ts | `user.types.ts` |
| 样式文件 | PascalCase + .module.scss | `UserCard.module.scss` |
| 变量 | camelCase | `currentUser`, `isLoading` |
| 常量 | UPPER_SNAKE_CASE | `MAX_RETRY_COUNT`, `API_BASE_URL` |
| 类型接口 | PascalCase | `interface User`, `type ApiResponse<T>` |

## TypeScript 规范

```typescript
// ✅ 优先使用 interface 定义对象类型
interface User {
  id: string;
  name: string;
  email: string;
}

// ✅ 使用 type 定义联合类型、工具类型
type UserRole = 'admin' | 'user' | 'guest';
type Nullable<T> = T | null;

// ✅ API 响应类型必须定义
interface ApiResponse<T = any> {
  code: number;
  message: string;
  data: T;
  success: boolean;
}

// ❌ 禁止使用 any
async function authenticate(credentials: any): Promise<any> { }
```

## React 组件规范

```typescript
// ✅ 推荐：使用 function 关键字
function ComponentName({ items, onSelect }: ComponentProps) {
  return <div>{/* ... */}</div>;
}

// ✅ 也可接受：FC 类型
const Dashboard: React.FC = () => <div>Dashboard</div>;

// ❌ 避免：箭头函数直接赋值
const UserList = (props) => <div />;
```

### Hooks 使用

```typescript
// ✅ useState 类型推断
const [count, setCount] = useState(0);
const [user, setUser] = useState<User | null>(null);

// ✅ useCallback 记忆化
const handleSave = useCallback(async (data: FormData) => {
  await saveData(data);
}, []);

// ✅ useMemo 缓存计算结果
const filteredUsers = useMemo(() => users.filter(user => user.active), [users]);

// ✅ useEffect 清理副作用
useEffect(() => {
  const subscription = subscribe();
  return () => subscription.unsubscribe();
}, []);

// ❌ 错误：条件调用 hooks
if (condition) {
  useEffect(() => { }, []);
}
```

### 组件结构顺序

```typescript
export default function ComponentName({ initialPageSize = 10 }: ComponentProps) {
  // 1. State 声明
  const [selectedRowKeys, setSelectedRowKeys] = useState<React.Key[]>([]);
  // 2. Hooks 调用
  const { data, isLoading } = useQuery(['items'], serviceApi.getItems);
  // 3. 事件处理函数
  const handleSelectChange = (keys: React.Key[]) => setSelectedRowKeys(keys);
  // 4. 渲染逻辑
  if (isLoading) return <div>Loading...</div>;
  return <Table dataSource={data?.list} />;
}
```

## 状态管理

### 技术选型

| 状态类型 | 技术方案 |
|----------|----------|
| 服务端状态（API 数据） | React Query |
| 客户端状态（用户、UI） | Zustand |

### Zustand Store

```typescript
// stores/userStore.ts
import { create } from 'zustand';
import { devtools, persist } from 'zustand/middleware';

interface UserState {
  currentUser: User | null;
  isAuthenticated: boolean;
  login: (credentials: LoginRequest) => Promise<void>;
  logout: () => void;
}

export const useUserStore = create<UserState>()(
  devtools(
    persist(
      (set) => ({
        currentUser: null,
        isAuthenticated: false,
        login: async (credentials) => {
          const response = await api.post('/auth/login', credentials);
          localStorage.setItem('token', response.data.data.token);
          set({ currentUser: response.data.data.user, isAuthenticated: true });
        },
        logout: () => {
          localStorage.removeItem('token');
          set({ currentUser: null, isAuthenticated: false });
        },
      }),
      { name: 'user-storage' }
    ),
    { name: 'UserStore' }
  )
);

// 使用
function UserProfile() {
  const { currentUser, login } = useUserStore();
  // 只订阅需要的字段（性能优化）
  const isAuthenticated = useUserStore((state) => state.isAuthenticated);
}
```

### React Query

```typescript
// hooks/useWarehouse.ts
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';

// Query Keys - 统一管理
export const warehouseKeys = {
  all: ['warehouses'] as const,
  lists: () => [...warehouseKeys.all, 'list'] as const,
  list: (params: any) => [...warehouseKeys.lists(), params] as const,
  detail: (id: string) => [...warehouseKeys.all, 'detail', id] as const,
};

// Query Hooks
export const useWarehouses = (params?: any) => {
  return useQuery({
    queryKey: warehouseKeys.list(params || {}),
    queryFn: async () => (await warehouseApi.getList(params)).data.data,
    staleTime: 5 * 60 * 1000,
  });
};

// Mutation Hooks
export const useCreateWarehouse = () => {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (data: any) => (await warehouseApi.create(data)).data.data,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: warehouseKeys.lists() }),
  });
};
```

## API 服务规范

```typescript
// services/client.ts
import axios from 'axios';

export const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL,
  timeout: 10000,
  headers: { 'Content-Type': 'application/json' },
});

// 请求拦截器
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

// 响应拦截器
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// services/api/warehouse.ts - 领域 API
export const warehouseApi = {
  getList: (params?: any) => api.get('/warehouses', { params }),
  getById: (id: string) => api.get(`/warehouses/${id}`),
  create: (data: any) => api.post('/warehouses', data),
  update: (id: string, data: any) => api.put(`/warehouses/${id}`, data),
  delete: (id: string) => api.delete(`/warehouses/${id}`),
};
```

### API 调用规范

#### 参数一致性原则

⚠️ **API 调用时的参数必须与接口定义的参数完全一致，包括参数名、类型和必填性。**

**正确做法**：
```typescript
// 接口定义
interface AddWhitelistParams {
  spuId: number;
  spuName?: string;
  remark?: string;
  createBy?: string;
}

// API 调用 - 参数与定义完全一致
await api.couponGoodsWhitelist.add({
  spuId: Number(values.spuId),
  spuName: '',
  remark: values.remark,
  createBy: userInfo?.name || '',
});
```

**错误做法**：
```typescript
// ❌ 参数名不一致（如 createBy vs createByName）
await api.couponGoodsWhitelist.add({
  spuId: Number(values.spuId),
  createByName: userInfo?.name, // 错误：应该是 createBy
});

// ❌ 缺少必填参数
await api.couponGoodsWhitelist.add({
  remark: values.remark,
  // 缺少 spuId
});

// ❌ 类型不匹配
await api.couponGoodsWhitelist.add({
  spuId: values.spuId, // 错误：应该是 number 类型
});

// ❌ 调用传递了接口未定义的参数
await api.couponGoodsWhitelist.add({
  spuId: Number(values.spuId),
  remark: values.remark,
  createTime: new Date(), // 错误：接口定义中没有 createTime 参数
});
```

#### 类型定义规范

```typescript
// ✅ 为 API 参数定义明确的接口
interface ApiParams {
  id: string;
  name: string;
  status?: number; // 可选参数使用 ? 标记
}

// ✅ 使用接口约束调用参数
async function updateItem(params: ApiParams) {
  await api.update(params);
}

// ❌ 避免使用 any 或松散的类型
async function updateItem(params: any) { }
```

## 样式规范

### 技术选型

| 场景 | 方案 |
|------|------|
| 简单布局/通用样式 | Tailwind 工具类 |
| 组件级样式/主题定制 | SCSS Modules |
| 全局样式/变量定义 | SCSS 全局文件 |
| 复杂动画/嵌套逻辑 | SCSS + Tailwind @apply |

### Tailwind 使用

```tsx
// 基础使用
<div className="flex items-center justify-between p-4 bg-white shadow rounded-lg">
  <h1 className="text-xl font-bold text-gray-900">标题</h1>
  <button className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700">按钮</button>
</div>

// 响应式
<div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">

// 状态样式
<button className={`px-4 py-2 rounded ${isActive ? 'bg-blue-600 text-white' : 'bg-gray-200'}`}>
```

### SCSS Module

```scss
// UserCard.module.scss
@use '@/assets/styles/variables' as *;

.user-card {
  background: white;
  border-radius: $radius-lg;
  padding: $spacing-lg;
  
  &:hover { box-shadow: $shadow-lg; }
  
  .name {
    font-size: $font-size-lg;
    font-weight: 600;
  }
}

.user-card.active { border-left: 4px solid $primary-color; }
```

```tsx
// 使用
import styles from './UserCard.module.scss';

<div className={`${styles['user-card']} ${isActive ? styles.active : ''}`}>
```

### Ant Design + Tailwind 混合

```tsx
<div className="flex flex-col gap-4 p-6">
  <div className="flex justify-between items-center">
    <h1 className="text-2xl font-bold">用户管理</h1>
    <Button type="primary" icon={<PlusOutlined />}>新增用户</Button>
  </div>
  <div className="card">
    <Table columns={columns} dataSource={data?.list} loading={isLoading} />
  </div>
</div>
```

## 性能优化

```typescript
// ✅ React.memo 避免不必要的重渲染
const WarehouseCard = React.memo(function WarehouseCard({ warehouse }: Props) {
  return <div>{warehouse.name}</div>;
});

// ✅ useMemo 缓存计算结果
const stats = useMemo(() => data.reduce((acc, item) => acc + item.value, 0), [data]);

// ✅ useCallback 缓存回调函数
const handleSubmit = useCallback((values: FormData) => mutation.mutate(values), [mutation]);

// ✅ 列表使用 key
{list.map(item => <WarehouseCard key={item.id} warehouse={item} />)}

// ✅ 代码分割与懒加载
const WarehouseList = lazy(() => import('./pages/warehouse'));
```

## 错误处理

```typescript
// ErrorBoundary 组件
export class ErrorBoundary extends Component<Props, State> {
  state: State = { hasError: false };
  static getDerivedStateFromError(error: Error): State { return { hasError: true, error }; }
  render() {
    if (this.state.hasError) return this.props.fallback || <div>出错了，请刷新页面重试</div>;
    return this.props.children;
  }
}

// App.tsx 中使用
<ErrorBoundary><Router /></ErrorBoundary>
```

## 最佳实践

| 类别 | DO ✅ | DON'T ❌ |
|------|-------|----------|
| 类型 | 使用 TypeScript 严格模式 | 使用 any 类型 |
| 组件 | 使用 function 关键字 | 使用过时的 class 组件 |
| 状态管理 | Zustand 管理客户端状态<br>React Query 管理服务端状态 | 直接修改 React Query 缓存<br>将服务端状态放入 Zustand |
| 样式 | Tailwind CSS + Ant Design | - |
| API | 按领域拆分 | - |
| 校验 | 使用 Zod 运行时校验 | - |
| 错误处理 | 错误边界处理 | - |
| 代码复用 | 抽取 hooks | 在循环中调用 hooks |
| 国际化 | 使用国际化方案 | 硬编码中文文案 |

## 状态管理决策

```
需要存储状态？
├── 服务端数据（API 返回）
│   └── ✅ React Query（自动缓存、重试、后台刷新）
└── 客户端状态（UI、用户）
    ├── 跨组件共享？
    │   ├── 是 → ✅ Zustand
    │   └── 否 → ✅ useState/useReducer
    └── 需要持久化？
        ├── 是 → Zustand + persist 中间件
        └── 否 → 普通 Zustand store
```

## 详细规范

**规范优先级**: 项目定制 > 公共规范（冲突时以定制为准）

| 规范类型 | 项目定制（若存在） | 公共规范 |
|----------|----------|----------|
| React+Electron编码规范 | - | [/doc/standard/React+Electron编码规范.md](/wiki/standard/React+Electron编码规范.md) |
