# Admin编码评审检查清单

适用于 Vue/React 中后台前端项目（TypeScript）。

## 基础规范

| 维度 | 检查项 |
|------|--------|
| **文件头注释** | 必须包含 `@Owners` 和 `@Title`、使用 `/** */` 格式 |
| **代码风格** | 4空格缩进、必须分号、多行末尾逗号、LF换行、对象属性简写 |
| **代码质量** | 禁止 `var`、优先 `const`、禁止 `debugger`、使用 `===`、禁止位运算 |

## TypeScript规范

| 维度 | 检查项 |
|------|--------|
| **类型定义** | 禁止 `any`（用 `unknown`）、禁止非空断言 `!`、类成员显式声明访问修饰符 |
| **类型位置** | 通用类型放 `@types/declares`（d开头文件）、使用命名空间组织、类型定义不含实际值 |

## React组件规范

| 维度 | 检查项 |
|------|--------|
| **JSX规范** | 布尔属性简写 `disabled`、自闭合标签、禁止字符串refs、列表必须有key |
| **组件导出** | 公共组件在 `@components/index.ts` 导出、同时导出自身和默认导出 |
| **组件结构** | 类组件继承 `AComponent`、使用泛型定义 Props/State、方法命名 `onXxx`/`handleXxx`/`getXxx`/`setXxx` |

## 模块规范

| 维度 | 检查项 |
|------|--------|
| **导入限制** | web禁止导入server模块、server禁止导入web模块、禁止导入 `_config` |
| **路径别名** | 使用别名 `fq-ecmiddle-sys-web-components/helpers/utils/consts/enums` |
| **导入顺序** | 第三方库 → 项目别名 → 相对路径 |

## 异步与请求规范

| 维度 | 检查项 |
|------|--------|
| **异步处理** | 禁止Promise executor中用async、异步操作必须有错误处理(try-catch/.catch) |
| **请求处理** | 使用 `hRequest.api.ControllerName.ActionName()`、禁止直接用fetch |
| **异常抛出** | 使用 `cError.Common()` / `cError.Noop`、异常收敛到 `onAppError` |

## 日志规范

| 维度 | 检查项 |
|------|--------|
| **日志输出** | 禁止 `console.log`（用 `hReport`）、禁止 `debugger` |
