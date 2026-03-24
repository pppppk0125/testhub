---
name: code-review
description: CodeReview技能框架 - 渐进式、领域化代码评审
---

# CodeReview 技能框架

渐进式、领域化代码评审，通过模块化检查清单实现精准评审，避免信息过载。

## 工作流

| 步骤 | 说明 |
|------|------|
| 代码分析 | 识别技术领域（Java/Python/小程序/Admin/数据库） |
| 领域匹配 | 根据文件类型和代码特征匹配检查清单 |
| 渐进评审 | 按优先级执行各领域检查 |
| 结果汇总 | 输出结构化评审报告 |

## 领域识别规则

| 文件类型 | 自动识别领域 |
|----------|--------------|
| `*.java` | Java编码（含API、RPC、缓存、MQ） |
| `*.py` | Python编码 |
| `*.tsx`/`*.ts` | 小程序（Taro框架）/ Admin（fq-ecmiddle-sys-*） |
| `*.dart` | Flutter编码 |
| SQL/DDL | 数据库 |

## 评审领域

| 领域 | 检查内容 |
|------|----------|
| Java编码 | 命名、日志、异常、并发、性能、安全、API/RPC/缓存/MQ规范 |
| Python编码 | 命名、类型注解、异常处理、分层架构、ORM规范 |
| 小程序编码 | 命名、组件设计、Taro规范、状态管理、性能优化 |
| Admin编码 | TypeScript规范、React组件、模块规范、异步请求处理 |
| Flutter编码 | 命名、Widget设计、状态管理、异步处理、性能优化、平台适配 |
| 数据库 | 命名、数据类型、索引、查询优化 |

## 使用方式

```
# 基础使用（自动识别领域）
/code-review {代码}

# 引用文件
/code-review @UserService.java
/code-review @user_service.py
/code-review @GoodsDetail.tsx

# 引用目录
/code-review @controller
```
# 指定领域
/code-review --domain=java {代码}
/code-review --domain=python {代码}
/code-review --domain=weapp {代码}
/code-review --domain=admin {代码}
/code-review --domain=flutter {代码}
/code-review --domains=java,db {代码}
```

## 验证步骤

1. **初步分析** - 识别关键技术组件
2. **规则匹配** - 匹配检查清单
3. **逐项检查** - 验证代码实现
4. **问题归类** - 按严重程度分类
5. **建议生成** - 提供修复建议

## 输出格式

以勾选列表输出各检查项结果：
- `- [x] 检查项` - 通过
- `- [ ] 检查项` - **[Critical/Suggestion]** 问题描述 → 修复建议

只输出有问题的检查项（`- [ ]`），通过项可省略，最终附上问题汇总。

## 资源

**检查清单**
- [java-checklist.md](./references/java-checklist.md) - Java编码
- [python-checklist.md](./references/python-checklist.md) - Python编码
- [weapp-checklist.md](./references/weapp-checklist.md) - 小程序编码
- [admin-checklist.md](./references/admin-checklist.md) - Admin编码
- [flutter-checklist.md](./references/flutter-checklist.md) - Flutter编码
- [db-checklist.md](./references/db-checklist.md) - 数据库

**严重等级定义**
- [severity-levels.md](./assets/severity-levels.md) - Critical/Suggestion 等级说明

**模板**
- [remediation-template.md](./assets/remediation-template.md) - 修复建议模板