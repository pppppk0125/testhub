---
name: business-wiki
description: 生成业务相关的Wiki文档，支持域文档、流程文档、规则文档三种类型。通过分析项目代码和project-index.yml，自动识别项目结构并生成规范的业务知识库文档。当用户需要生成业务文档、维护Wiki知识库、或整理业务流程时使用。
---

# 业务Wiki文档生成器

## 核心能力

| 能力 | 说明 |
|------|------|
| 项目分析 | 通过 project-index.yml 理解项目结构和依赖关系 |
| 代码阅读 | 自动拉取项目代码，分析核心业务逻辑 |

### 项目索引配置

**配置文件路径**：`.qoder/skills/spec-flow/references/project-index.yml`

该文件定义了所有项目的Git仓库信息、依赖关系和业务标签，用于：
- 根据域名称匹配对应的项目（如"支付域"匹配 `meiji-pay`、`fengqun-proxy-pay`）
- 获取项目的Git仓库地址进行代码拉取
- 识别项目间的依赖关系
| 文档生成 | 生成域文档、流程文档、规则文档三种类型 |
| 知识整合 | 整合分散的业务知识到统一Wiki结构 |

## 文档类型

| 类型 | 存放路径 | 内容范围 | 参考示例 |
|------|----------|----------|----------|
| 域文档 | `wiki/domain/` | 业务领域的全面描述，包含流程和规则 | `订单域.md` |
| 流程文档 | `wiki/flow/` | 具体业务流程的详细步骤 | `下单流程.md` |
| 规则文档 | `wiki/rule/` | 业务规则、计算逻辑、约束条件 | `定价规则.md` |

### 文档层级关系

```
域文档（最大粒度）
├── 包含多个流程文档
│   └── 每个流程引用相关规则文档
└── 包含多个规则文档
```

## 使用方式

### 生成指定域的Wiki

```
/business-wiki domain 订单域
/business-wiki domain 订单域 --branch develop
```

### 生成指定流程的Wiki

```
/business-wiki flow 下单流程
/business-wiki flow 下单流程 --branch feature-v2
```

### 生成指定规则的Wiki

```
/business-wiki rule 定价规则
/business-wiki rule 定价规则 --branch develop
```

### 批量生成项目Wiki

```
/business-wiki project meiji-order
/business-wiki project meiji-order --branch develop
```

### 检查并提醒生成Wiki

```
/business-wiki check
```

### 参数说明

| 参数 | 说明 | 示例 |
|------|------|------|
| `--branch` | 指定Git分支 | `--branch develop` |
| `--force` | 强制生成，跳过repowiki检查 | `--force` |

## 执行步骤概要

| 步骤 | 任务 | 说明 |
|------|------|------|
| 1 | 解析参数 | 识别domain/flow/rule/project/check意图，提取branch/force参数 |
| 2 | 匹配项目 | 从project-index.yml匹配相关项目 |
| 3 | 拉取代码 | 使用/git clone拉取指定分支 |
| 4 | 检查repowiki | 检查项目级Wiki，决定生成策略 | 详见 [workflows.md](./references/workflows.md) |
| 5 | 检查版本 | 对比Git版本判断变更类型 | 详见 [versioning.md](./references/versioning.md) |
| 6 | 分析代码 | 提取实体、枚举、Service方法、业务规则 |
| 7 | 创建目录 | 按域创建flow/和rule/子目录 |
| 8 | 生成文档 | 生成域/流程/规则文档 | 模板见 [references/](./references/) |
| 9 | 更新关联 | 在域文档中添加流程和规则链接 |
| 10 | 输出结果 | 列出生成文档列表和摘要 |

详细工作流程说明 → [workflows.md](./references/workflows.md)

## 输出位置与文档组织

### 目录结构规范

```
wiki/
├── domain/                    # 域文档（入口索引）
│   ├── 订单域.md
│   ├── 购物车域.md
│   └── ...
├── flow/                      # 流程文档根目录
│   └── cart/                 # 购物车域流程
│       ├── 加购流程.md
│       └── ...
└── rule/                      # 规则文档根目录
    └── cart/                 # 购物车域规则
        └── 购物车规则.md
```

### 域标识与目录映射

| 域名称 | flow目录 | rule目录 | 项目标识 |
|--------|----------|----------|----------|
| 购物车域 | `flow/cart/` | `rule/cart/` | fengqun-cart |
| 订单域 | `flow/order/` | `rule/order/` | meiji-order |
| 支付域 | `flow/pay/` | `rule/pay/` | meiji-pay |
| 商品域 | `flow/goods/` | `rule/goods/` | meiji-goods |
| 用户域 | `flow/user/` | `rule/user/` | meiji-user |

### 域文档关联格式

```markdown
# {域名}

## 概述
...

## 相关流程

| 流程 | 文档路径 |
|------|----------|
| 加购流程 | [加购流程](./cart/flow/加购流程.md) |

## 相关规则

| 规则 | 文档路径 |
|------|----------|
| 购物车规则 | [购物车规则](./cart/rule/购物车规则.md) |
```

## 生成原则

### 规则文档原则

| 原则 | 说明 |
|------|------|
| 业务实体独立性 | 不同实体（如满减活动vs满减券）即使逻辑相似，也生成独立文档 |
| 禁止推断 | 必须基于代码实际存在的逻辑生成，禁止根据常识推断 |

### 流程文档原则

| 原则 | 说明 |
|------|------|
| 代码驱动 | 严格基于代码中实际存在的接口生成，禁止推断不存在的流程 |
| 方法对应 | 每个public Service方法对应一个流程文档 |

详细原则说明 → [principles.md](./references/principles.md)

## 质量检查

| 检查项 | 标准 |
|--------|------|
| 代码一致性 | 流程步骤与代码实现一致 |
| 接口覆盖度 | 每个public方法都有对应流程 |
| 无推断内容 | 无代码中不存在的流程或步骤 |
| 域关联完整性 | 域文档包含所有关联流程和规则链接 |
| 目录规范性 | 文档存放在正确的域子目录下 |
| 版本标识 | 文档包含version（Git short hash）、git_commit、git_branch |
| 变更记录 | 只保留最新一条变更记录 |
| source_ref | 流程文档包含关联代码接口引用 |

## 注意事项

| 项 | 说明 |
|----|------|
| 项目级Wiki优先 | 如项目已有 `repowiki/`，优先维护项目级Wiki |
| 文档一致性 | 生成的文档需与代码保持一致 |
| 增量更新 | 支持对已存在文档进行增量更新 |
| 模板参考 | 参考 [references/](./references/) 中的模板和原则 |

## 参考文档

| 文档 | 内容 |
|------|------|
| [domain-template.md](./references/domain-template.md) | 域文档模板 |
| [flow-template.md](./references/flow-template.md) | 流程文档模板 |
| [rule-template.md](./references/rule-template.md) | 规则文档模板 |
| [principles.md](./references/principles.md) | 生成原则与可拓展内容识别 |
| [versioning.md](./references/versioning.md) | 版本管理与增量更新 |
| [workflows.md](./references/workflows.md) | 详细工作流程（步骤1-10） |
