---
trigger: model_decision
description: 在 Taro 3 + React 18 + TypeScript 小程序项目中生效
---

# 小程序编码规则

适用于 Taro 3 + React 18 + TypeScript 小程序项目。**加粗条目**为 AI 代码评审必检项。

## 命名规范

| 对象 | 规则 | 示例 |
|------|------|------|
| 变量/函数 | lowerCamelCase | `userName`、`loadUserList()` |
| 常量/枚举 | 全大写下划线 | `MAX_RETRY_COUNT` |
| 组件 | PascalCase | `UserProfile` |
| 对外事件 props | `onXxx` | `onSubmit`、`onChange` |
| 内部事件处理 | `handleXxx` | `handleClick` |
| Helper 工具类 | `hXxx` | `hRequest`、`hLogger` |
| Storage Key | 定义在 `cStorageKeys.ts` | **禁止硬编码字符串 key** |

**方法前缀语义**

| 前缀 | 含义 | 示例 |
|------|------|------|
| `load`/`fetch` | 加载数据 | `loadUserList()` |
| `get` | 获取单个 | `getUserById()` |
| `handle` | 事件处理 | `handleSubmit()` |
| `on` | 对外回调 prop | `onConfirm` |
| `is`/`has` | 布尔判断 | `isValid`、`hasPermission` |

**禁止在业务代码中散落魔法数字或魔法字符串**

## 文件头注释（ESLint 强制）

```typescript
/**
 * @Owners yourName
 * @Title 文件职责简述
 */
```

## 组件设计

**组件拆分**

- **单文件不得超过 500 行**（不含类型定义和注释）
- 高频更新区域拆分为独立组件，避免父组件重渲染
- 合理使用 `React.memo`、`useMemo`、`useCallback`

**动态组件引入（ESLint 强制）**

```typescript
// ✅ 正确
const CartModal = Taro.lazy(() => import('dynamicComponents/cart/CartModal'));

// ❌ 错误：同步引入（ESLint 报错）
import CartModal from 'dynamicComponents/cart/CartModal';
```

**页面间代码隔离（ESLint 强制）**

**禁止在一个页面中 import 另一个页面的入口文件**，共享逻辑提取到 `helpers/`、`hooks/` 或 `utils/`。

**列表渲染**

- **禁止使用数组索引作为 `key`**（纯静态骨架屏除外）
- 大型列表优先考虑虚拟列表、分页或懒加载

## 状态管理

- 只将 UI 渲染必需的数据放入 `useState` 或全局 store
- 避免深层嵌套对象直接作为状态，优先用展开运算符做不可变更新
- 全局 store 只存放跨页面共享的核心数据

## Taro 组件库使用（ESLint 强制）

| 要求 | 说明 |
|------|------|
| ✅ 使用 `@tarojs/components` | `View`、`Text`、`Image`、`ScrollView` |
| ❌ 禁止原生 HTML 标签 | `div`、`span`、`img` 等 |

**fq-weapp-ui（核心基础库）**

| 组件 | 用途 |
|------|------|
| `FQButton` | 按钮，支持尺寸、颜色、loading |
| `FQTitle` / `FQText` | 标题和正文 |
| `FQInput` / `FQTextarea` | 输入框 |
| `FQForm` | 表单容器及 Item |
| `FQModal` | 弹窗 |
| `FQNoticeBar` | 通告栏 |
| `FQCard` | 卡片容器 |
| `FQTag` | 标签 |
| `FQNumeral` / `FQBadge` | 数字显示和徽标 |
| `FQWaterMark` | 水印 |

**fq-weapp-ui-pro（业务组件库）**

| 组件 | 用途 |
|------|------|
| `FQGoodsCard` | 商品卡片，**新增商品展示必须优先使用** |
| `FQPrice` | 价格展示，统一格式化 |
| `FQSearch` | 搜索栏 |

**AI 评审重点**

| 手写代码场景 | 必须替换为 |
|--------------|-----------|
| 多层 `View` 嵌套展示商品图片+标题+价格 | `FQGoodsCard` |
| `price.toFixed(2)`、拼接 `¥` 符号 | `FQPrice` |
| `font-weight: 600` 实现基础按钮/标题 | `FQButton` / `FQTitle` |

## 图片资源（ESLint 强制）

**所有网络图片必须经过 `hOssAction.resizeImageToWebpAndInterlace()` 处理**，本地静态资源（Sprite 图、tabbar 图标）除外。

```typescript
// ✅ 正确
<Image src={hOssAction.resizeImageToWebpAndInterlace(item.imageUrl)} />

// ❌ 错误（ESLint 警告）
<Image src={item.imageUrl} />
```

## 网络请求与错误处理

- **所有 API 请求必须使用 `hRequest` 封装**，禁止直接调用 `Taro.request()`
- **禁止空 `catch` 块**和无回调的 `.catch()`
- catch 块内至少调用 `hLogger.error()` 或向用户展示错误提示

```typescript
// ✅ 正确
try {
    const res = await hRequest.api.goods.detail({ id });
    setDetail(res);
} catch (error) {
    hLogger.error({ desc: 'goods detail fetch error', error });
    hTaro.showToast('加载失败，请重试');
}

// ❌ 错误：空 catch
try { ... } catch (e) {}

// ❌ 错误：.catch() 无回调
fetchData().catch();
```

## 副作用与内存管理

**`useEffect` 中注册的事件监听、定时器、订阅，必须在返回的清理函数中取消**。

```typescript
// ✅ 正确
useEffect(() => {
    const timer = setInterval(tick, 1000);
    return () => clearInterval(timer);
}, []);
```

## 性能优化

- **高频事件回调必须使用节流或防抖**，按需引入 `lodash/throttle` 或 `lodash/debounce`
- **禁止 `import { throttle } from 'lodash'` 整体引入**
- 避免在渲染关键路径执行长时间同步计算
- 控制分包体积，**禁止在主包中引入仅分包使用的大体积依赖**

```typescript
// ✅ 正确
import throttle from 'lodash/throttle';

// ❌ 错误
import { throttle } from 'lodash';
```

## TypeScript 规范

| 规则 | 要求 |
|------|------|
| 禁止 `any` | 使用 `unknown` 配合类型守卫 |
| 禁止 `@ts-ignore` / `@ts-nocheck` | 严格类型检查 |
| 组件 props | 必须用 `interface` 或 `type` 显式声明 |
| 包装类型 | 禁止 `String`、`Number`、`Boolean`、`Object`、`Function`，使用原始类型 |

业务状态、枚举值集中定义在 `src/consts/`。

## 日志规范

**禁止裸露的 `console.log` / `console.warn` / `console.error`**，统一使用 `hLogger`。

```typescript
// ✅ 正确
hLogger.error({ desc: '商品详情加载失败', error, goodsId });
hLogger.info({ desc: '用户进入页面', page: 'GoodsDetail' });

// ❌ 错误
console.log('start refund', res);
console.error('error', e);
```

| 级别 | 场景 |
|------|------|
| `info` | 关键业务流程、用户行为 |
| `warn` | 降级/兜底处理 |
| `error` | 异常堆栈、请求失败 |
| `api` | 接口调用记录 |

**日志禁忌**：禁止 `console.*`、临时调试代码上线前必须删除

## 安全规范

| 场景 | 要求 |
|------|------|
| XSS 防护 | 禁止将不可信数据通过 `innerHTML` 注入；`rich-text` 须转义 |
| 敏感信息 | 不在代码中硬编码 Token、私钥 |
| 持久存储 | 避免保存明文敏感数据（手机号、身份证） |
| Storage Key | 通过 `cStorageKeys` 常量引用，**禁止硬编码** |

## 详细规范

**规范优先级**：项目定制 > 公共规范（冲突时以定制为准）

| 规范类型 | 项目定制（若存在） | 公共规范 |
|----------|----------|----------|
| 小程序编码 | [/doc/standard/小程序编码规范.md](/doc/standard/小程序编码规范.md) | [/wiki/standard/小程序编码规范.md](/wiki/standard/小程序编码规范.md) |
