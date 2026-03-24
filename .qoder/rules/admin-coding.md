---
trigger: model_decision
description: 在 Caibird + React + TypeScript 中台管理后台项目中生效
---

# Admin 编码规则

适用于 Caibird + React + TypeScript 中台管理后台项目。**加粗条目**为 AI 代码评审必检项。

## 文件头注释（ESLint 强制）

```typescript
/**
 * @Owners yourName
 * @Title 文件职责简述
 */
```

## 命名规范

| 对象 | 规则 | 示例 |
|------|------|------|
| 变量/函数 | lowerCamelCase | `userName`、`loadUserList()` |
| 常量/枚举 | 全大写下划线 | `MAX_RETRY_COUNT` |
| 组件类 | PascalCase | `UserManagePage` |
| 事件处理 | `onXxx` / `handleXxx` | `onSubmit`、`handleClick` |
| 数据获取 | `getXxx` / `fetchXxx` | `getUserList` |
| 数据设置 | `setXxx` | `setVisible` |

**方法访问修饰符（ESLint 强制）**

| 修饰符 | 用途 |
|--------|------|
| `public` | 对外暴露的方法 |
| `protected` | 子类可访问 |
| `private` | 私有方法 |

## TypeScript 规范

| 规则 | 要求 |
|------|------|
| **禁止 `any`** | 使用具体类型或 `unknown` |
| **禁止非空断言 `!`** | 使用类型守卫或可选链 |
| **类成员必须显式声明修饰符** | `public`、`private`、`protected` |
| 组件 props/state | 必须用 `type` 显式声明 |
| 包装类型 | 禁止 `String`、`Number`、`Boolean`、`Object`，使用原始类型 |

**类型定义位置**

| 类型范围 | 位置 | 命名 |
|----------|------|------|
| 通用类型 | `@types/declares` | 文件名以 `d` 开头 |
| 第三方库扩展 | `@types/extend` | - |
| 模块内部 | 模块内定义 | - |

**类型引用示例**

```typescript
// ✅ 正确：从 API 类型推导
type DataItem = Caibird.dFetch.Api['AccountManage']['queryPage']['rsp']['list'][number];
type Props = Caibird.dp.Obj;
type State = { visible: boolean };

// ❌ 错误
type Props = any;
const data: string! = value;  // 禁止非空断言
```

## 代码风格

| 规则 | 要求 |
|------|------|
| 缩进 | 4 个空格（禁止 Tab） |
| 分号 | 必须使用 |
| 多行末尾逗号 | 必须 |
| 换行符 | LF（Unix 风格） |
| 对象属性简写 | `{ name }` 而非 `{ name: name }` |

```typescript
// ✅ 正确
const obj = {
    name: 'test',
    age: 18,
};
const fn = () => true;

// ❌ 错误
const obj = { name: 'test', age: 18 };  // 缺少末尾逗号
```

## React 组件规范

**组件结构**

```typescript
type Props = Caibird.dp.Obj;
type State = { visible: boolean };

class MyComponent extends ATablePage<Props, State, DataItem, ToolValue> {
    public constructor(props: Props) {
        super(props);
        this.initState({ visible: false });
    }

    protected readonly getDataSource = async () => { /* ... */ };

    public render() { /* ... */ }
}

export default MyComponent;
```

**JSX 规范**

| 规则 | 要求 |
|------|------|
| 布尔值属性 | `<Component disabled />` 而非 `disabled={true}` |
| 自闭合标签 | `<Component />` 而非 `<Component></Component>` |
| 列表渲染 | **必须提供唯一 `key`** |
| 组件导出 | 同时导出自身和默认导出 |

```typescript
// ✅ 正确
{list.map(item => <Item key={item.id} disabled />)}

// ❌ 错误
{list.map(item => <Item disabled={true}></Item>)}  // 缺少 key，布尔值错误，未自闭合
```

## 导入规范

**路径别名**

| 别名 | 用途 |
|------|------|
| `fq-ecmiddle-sys-web-components` | 公共组件 |
| `fq-ecmiddle-sys-web-helpers` | 工具函数 |
| `fq-ecmiddle-sys-web-utils` | 工具类 |
| `fq-ecmiddle-sys-web-consts` | 常量 |
| `fq-ecmiddle-sys-web-enums` | 枚举 |

**导入限制**

| 规则 | 说明 |
|------|------|
| ❌ `web` 禁止导入 `server` | 模块隔离 |
| ❌ `server` 禁止导入 `web` | 模块隔离 |
| ❌ 禁止导入 `**/_config` | 配置隔离 |
| ✅ 优先使用路径别名 | 避免相对路径 |

```typescript
// ✅ 正确
import { ATablePage, AuthButton } from 'fq-ecmiddle-sys-web-components';
import { hPrompt, hRequest } from 'fq-ecmiddle-sys-web-helpers';

// ❌ 错误
import { hRequest } from 'fq-ecmiddle-sys-server-helpers';  // web 不能导入 server
```

## 请求处理

**所有 API 请求必须使用 `hRequest` 封装**

```typescript
// ✅ 正确
const rsp = await hRequest.api.AccountManage.queryPage({
    page: pagination.current,
    userName: initFormValue.userName,
});

// ❌ 错误
const rsp = await fetch('/api/accountManage/queryPage', { ... });
```

**请求选项**

| 参数 | 说明 |
|------|------|
| `noHandle` | 返回原始回包 |
| `timeout` | 超时时间 |
| `contentType` | 内容类型（默认 json） |
| `isFormRequest` | 是否表单请求 |
| `type` | 请求类型（默认 POST） |
| `noReportError` | 不记录异常日志 |

## 错误处理

**禁止空 `catch` 块**

```typescript
// ✅ 正确
try {
    const rsp = await hRequest.api.AccountManage.queryPage({});
    return rsp;
} catch (error) {
    hPrompt.error('获取数据失败');
    throw error;
}

// ❌ 错误
try { ... } catch (e) {}  // 空 catch
fetchData().catch();       // 无回调
```

**异常抛出**

```typescript
import { cError } from 'fq-ecmiddle-sys-web-consts';

if (!data) {
    throw cError.Common('数据不存在');
}
```

## 代码质量

| 规则 | 要求 |
|------|------|
| **禁止 `var`** | 使用 `const` 或 `let` |
| **禁止 `console.log`** | 使用 `hReport` |
| **禁止 `debugger`** | ESLint 报错 |
| 优先 `const` | 需重新赋值时用 `let` |
| 优先箭头函数 | `() => {}` 而非 `function() {}` |
| 严格相等 | `===` 而非 `==` |
| 禁止位运算 | `&`、`\|`、`^` 等 |

## 日志规范

**禁止裸露的 `console.*`，使用 `hReport`**

```typescript
// ✅ 正确
hReport.error('商品详情加载失败', { error, goodsId });
hReport.info('用户进入页面', { page: 'GoodsDetail' });

// ❌ 错误
console.log('start refund', res);
console.error('error', e);
```

## 详细规范

**规范优先级**：项目定制 > 公共规范（冲突时以定制为准）

| 规范类型 | 项目定制（若存在） | 公共规范 |
|----------|----------|----------|
| Admin 编码 | [/doc/standard/Admin编码规范.md](/doc/standard/Admin编码规范.md) | [/wiki/standard/Admin编码规范.md](/wiki/standard/Admin编码规范.md) |
