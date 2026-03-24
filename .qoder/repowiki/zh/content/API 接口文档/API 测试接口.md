# API 测试接口

<cite>
**本文档引用的文件**
- [apps/api_testing/models.py](file://apps/api_testing/models.py)
- [apps/api_testing/views.py](file://apps/api_testing/views.py)
- [apps/api_testing/urls.py](file://apps/api_testing/urls.py)
- [apps/api_testing/serializers.py](file://apps/api_testing/serializers.py)
- [apps/api_testing/utils.py](file://apps/api_testing/utils.py)
- [apps/api_testing/variable_resolver.py](file://apps/api_testing/variable_resolver.py)
- [apps/api_testing/operation_logger.py](file://apps/api_testing/operation_logger.py)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖分析](#依赖分析)
7. [性能考量](#性能考量)
8. [故障排查指南](#故障排查指南)
9. [结论](#结论)
10. [附录：接口清单与示例](#附录接口清单与示例)

## 简介
本文件面向 TestHub 平台的 API 测试功能，提供全面的接口文档，涵盖：
- 项目、集合、接口的 CRUD 操作
- 环境管理（变量、切换、解析）
- 接口执行（单接口、批量/套件执行、断言）
- 请求历史（查询、对比、回归）
- 定时任务（创建、调度、通知）
- 断言管理（类型、组合）
- 仪表盘统计与 AI 辅助能力

目标是帮助开发者与测试工程师快速理解并正确使用平台 API。

## 项目结构
API 测试相关代码集中在 apps/api_testing 子模块，采用“视图集 + 序列化器 + 模型”的分层设计，并通过统一的路由注册暴露 REST 接口。

```mermaid
graph TB
subgraph "API 测试模块"
U["urls.py<br/>路由注册"] --> V["views.py<br/>视图集"]
V --> S["serializers.py<br/>序列化器"]
V --> M["models.py<br/>数据模型"]
V --> UT["utils.py<br/>断言与执行工具"]
V --> OR["operation_logger.py<br/>操作日志"]
V --> VR["variable_resolver.py<br/>变量解析器(兼容)"]
end
```

图表来源
- [apps/api_testing/urls.py:14-31](file://apps/api_testing/urls.py#L14-L31)
- [apps/api_testing/views.py:65-113](file://apps/api_testing/views.py#L65-L113)
- [apps/api_testing/serializers.py:31-123](file://apps/api_testing/serializers.py#L31-L123)
- [apps/api_testing/models.py:9-160](file://apps/api_testing/models.py#L9-L160)
- [apps/api_testing/utils.py:8-106](file://apps/api_testing/utils.py#L8-L106)
- [apps/api_testing/operation_logger.py:8-38](file://apps/api_testing/operation_logger.py#L8-L38)
- [apps/api_testing/variable_resolver.py:1-8](file://apps/api_testing/variable_resolver.py#L1-L8)

章节来源
- [apps/api_testing/urls.py:14-31](file://apps/api_testing/urls.py#L14-L31)

## 核心组件
- 视图集（ViewSets）：提供 CRUD 与扩展动作（如执行、激活、统计等）
- 序列化器（Serializers）：负责数据校验、嵌套关系与展示字段
- 模型（Models）：定义项目、集合、接口、环境、历史、套件、执行、定时任务、通知等实体
- 工具（Utils）：断言执行、单接口/套件执行封装
- 日志（OperationLogger）：统一记录用户操作

章节来源
- [apps/api_testing/views.py:65-113](file://apps/api_testing/views.py#L65-L113)
- [apps/api_testing/serializers.py:31-123](file://apps/api_testing/serializers.py#L31-L123)
- [apps/api_testing/models.py:9-160](file://apps/api_testing/models.py#L9-L160)
- [apps/api_testing/utils.py:8-106](file://apps/api_testing/utils.py#L8-L106)
- [apps/api_testing/operation_logger.py:8-38](file://apps/api_testing/operation_logger.py#L8-L38)

## 架构总览
API 测试模块通过 DRF Router 自动注册多个 ViewSet，形成 RESTful 路由体系；视图集中实现权限控制、过滤、分页与业务逻辑；序列化器负责字段映射与校验；工具模块封装断言与执行流程；模型层承载数据与关系。

```mermaid
graph TB
C["客户端"] --> R["Router<br/>/api-testing/"]
R --> P["Projects"]
R --> C2["Collections"]
R --> RQ["Requests"]
R --> E["Environments"]
R --> H["Histories"]
R --> SU["Test Suites"]
R --> SE["Scheduled Tasks"]
R --> N["Notification Logs"]
R --> O["Operation Logs"]
R --> D["Dashboard Stats"]
R --> A["AI Service Configs"]
```

图表来源
- [apps/api_testing/urls.py:14-31](file://apps/api_testing/urls.py#L14-L31)

## 详细组件分析

### 1) 项目管理（ApiProject）
- 路由：/api-testing/projects/
- 主要字段：名称、描述、类型（HTTP/WebSocket）、状态、起止日期、负责人、成员
- 关键行为：
  - 创建/更新/删除均记录操作日志
  - 支持创建示例项目（含集合与接口样例）

章节来源
- [apps/api_testing/views.py:65-113](file://apps/api_testing/views.py#L65-L113)
- [apps/api_testing/serializers.py:31-75](file://apps/api_testing/serializers.py#L31-L75)
- [apps/api_testing/models.py:9-41](file://apps/api_testing/models.py#L9-L41)

### 2) 集合管理（ApiCollection）
- 路由：/api-testing/collections/
- 层级关系：支持父子集合（树形结构），用于接口分类与组织
- 关键行为：创建/更新/删除记录操作日志

章节来源
- [apps/api_testing/views.py:231-278](file://apps/api_testing/views.py#L231-L278)
- [apps/api_testing/serializers.py:77-91](file://apps/api_testing/serializers.py#L77-L91)
- [apps/api_testing/models.py:43-63](file://apps/api_testing/models.py#L43-L63)

### 3) 接口管理（ApiRequest）
- 路由：/api-testing/requests/
- 字段要点：名称、描述、类型（HTTP/WebSocket）、方法（GET/POST/...）、URL、请求头、URL参数、请求体、认证、前后脚本、断言、排序、所属集合
- 关键行为：
  - 创建时根据集合所属项目类型自动设置接口类型
  - 支持执行动作：按环境变量解析后发起请求，执行断言，记录历史
  - 支持批量删除历史

章节来源
- [apps/api_testing/views.py:280-552](file://apps/api_testing/views.py#L280-L552)
- [apps/api_testing/serializers.py:93-123](file://apps/api_testing/serializers.py#L93-L123)
- [apps/api_testing/models.py:65-110](file://apps/api_testing/models.py#L65-L110)
- [apps/api_testing/utils.py:28-106](file://apps/api_testing/utils.py#L28-L106)

### 4) 环境管理（Environment）
- 路由：/api-testing/environments/
- 字段要点：名称、作用域（全局/局部）、变量、是否激活、所属项目
- 关键行为：
  - 激活动作：按作用域取消同级其他激活项，确保唯一激活
  - 校验：局部环境必须关联项目

章节来源
- [apps/api_testing/views.py:554-626](file://apps/api_testing/views.py#L554-L626)
- [apps/api_testing/serializers.py:125-156](file://apps/api_testing/serializers.py#L125-L156)
- [apps/api_testing/models.py:112-136](file://apps/api_testing/models.py#L112-L136)

### 5) 请求历史（RequestHistory）
- 路由：/api-testing/histories/
- 字段要点：关联请求、环境、请求数据、响应数据、状态码、响应时间、错误信息、断言结果、执行者、执行时间
- 关键行为：支持批量删除历史

章节来源
- [apps/api_testing/views.py:628-664](file://apps/api_testing/views.py#L628-L664)
- [apps/api_testing/serializers.py:158-170](file://apps/api_testing/serializers.py#L158-L170)
- [apps/api_testing/models.py:138-160](file://apps/api_testing/models.py#L138-L160)

### 6) 测试套件（TestSuite）与执行（TestExecution）
- 路由：/api-testing/test-suites/、/api-testing/test-executions/
- 字段要点：名称、描述、所属项目、环境、包含的请求（多对多）、执行记录
- 关键行为：
  - 套件执行：遍历启用的请求，按环境变量解析后逐一执行，收集断言结果与统计
  - 执行记录：记录状态、耗时、通过/失败计数、结果明细

章节来源
- [apps/api_testing/views.py:666-807](file://apps/api_testing/views.py#L666-L807)
- [apps/api_testing/serializers.py:180-216](file://apps/api_testing/serializers.py#L180-L216)
- [apps/api_testing/models.py:162-236](file://apps/api_testing/models.py#L162-L236)
- [apps/api_testing/utils.py:108-291](file://apps/api_testing/utils.py#L108-L291)

### 7) 定时任务（ScheduledTask）与通知（NotificationLog/TaskNotificationSetting）
- 路由：/api-testing/scheduled-tasks/、/api-testing/notification-logs/、/api-testing/task-notification-settings/
- 字段要点：任务类型（套件/接口）、触发类型（Cron/间隔/单次）、配置、状态、下次运行时间、通知开关与邮箱列表
- 关键行为：
  - 校验：不同触发类型需满足相应约束（如间隔不得小于阈值、单次时间需在未来）
  - 计算下次运行时间与是否应运行
  - 通知设置：支持邮箱与 Webhook 机器人，支持自定义覆盖

章节来源
- [apps/api_testing/views.py:808-1100](file://apps/api_testing/views.py#L808-L1100)
- [apps/api_testing/serializers.py:218-427](file://apps/api_testing/serializers.py#L218-L427)
- [apps/api_testing/models.py:239-353](file://apps/api_testing/models.py#L239-L353)
- [apps/api_testing/models.py:394-550](file://apps/api_testing/models.py#L394-L550)

### 8) 仪表盘与 AI 辅助
- 路由：/api-testing/dashboard/stats/
- 功能：统计项目、接口、套件、历史数量
- AI 配置：/api-testing/ai-service-configs/，支持连接测试、参数描述补全、模拟数据生成、参数命名规范化、API 文档提取

章节来源
- [apps/api_testing/views.py:2353-2391](file://apps/api_testing/views.py#L2353-L2391)
- [apps/api_testing/views.py:2394-2792](file://apps/api_testing/views.py#L2394-L2792)
- [apps/api_testing/serializers.py:792-800](file://apps/api_testing/serializers.py#L792-L800)

## 依赖分析
- 视图集依赖序列化器进行数据校验与展示
- 视图集依赖工具模块执行断言与请求执行
- 视图集依赖模型层进行数据持久化与关系查询
- 操作日志独立于业务流程，仅做记录，不影响主流程

```mermaid
graph LR
V["views.py"] --> S["serializers.py"]
V --> M["models.py"]
V --> U["utils.py"]
V --> L["operation_logger.py"]
V --> VR["variable_resolver.py"]
```

图表来源
- [apps/api_testing/views.py:24-54](file://apps/api_testing/views.py#L24-L54)
- [apps/api_testing/serializers.py:15-20](file://apps/api_testing/serializers.py#L15-L20)
- [apps/api_testing/models.py:24-29](file://apps/api_testing/models.py#L24-L29)
- [apps/api_testing/utils.py:4-6](file://apps/api_testing/utils.py#L4-L6)
- [apps/api_testing/operation_logger.py:5-6](file://apps/api_testing/operation_logger.py#L5-L6)
- [apps/api_testing/variable_resolver.py:5](file://apps/api_testing/variable_resolver.py#L5)

## 性能考量
- 请求执行默认超时控制（例如 30 秒），避免阻塞
- 断言执行在内存中进行，建议合理配置断言数量与复杂度
- 分页：历史查询默认分页大小为 20，最大 1000
- 套件执行按顺序逐一请求，建议控制套件规模与并发策略（当前为串行）

章节来源
- [apps/api_testing/views.py:440-451](file://apps/api_testing/views.py#L440-L451)
- [apps/api_testing/views.py:757-764](file://apps/api_testing/views.py#L757-L764)
- [apps/api_testing/views.py:628-636](file://apps/api_testing/views.py#L628-L636)

## 故障排查指南
- 断言失败定位：查看历史记录中的断言结果字段，逐条核对期望/实际值与错误信息
- 环境变量未生效：确认当前激活的环境作用域与项目匹配，检查变量键名与占位符格式
- 请求异常：查看历史记录的错误信息字段，结合响应状态码与响应体定位问题
- 定时任务未运行：检查任务状态、下次运行时间、触发类型配置与通知设置

章节来源
- [apps/api_testing/utils.py:8-106](file://apps/api_testing/utils.py#L8-L106)
- [apps/api_testing/views.py:574-593](file://apps/api_testing/views.py#L574-L593)
- [apps/api_testing/models.py:311-353](file://apps/api_testing/models.py#L311-L353)

## 结论
本模块提供了从项目/集合/接口到环境、历史、套件、定时任务与通知的完整 API 测试闭环，配合断言与仪表盘统计，能够支撑日常接口测试与自动化执行。建议在生产环境中结合环境变量管理与断言策略，持续完善回归与监控。

## 附录：接口清单与示例

### 1) 项目管理（ApiProject）
- 列表与检索：GET /api-testing/projects/
- 创建：POST /api-testing/projects/
- 详情：GET /api-testing/projects/{id}/
- 更新：PUT /api-testing/projects/{id}/
- 删除：DELETE /api-testing/projects/{id}/
- 示例动作：POST /api-testing/projects/create-sample/

章节来源
- [apps/api_testing/urls.py:16](file://apps/api_testing/urls.py#L16)
- [apps/api_testing/views.py:65-113](file://apps/api_testing/views.py#L65-L113)

### 2) 集合管理（ApiCollection）
- 列表与过滤：GET /api-testing/collections/
- 创建：POST /api-testing/collections/
- 详情：GET /api-testing/collections/{id}/
- 更新：PUT /api-testing/collections/{id}/
- 删除：DELETE /api-testing/collections/{id}/

章节来源
- [apps/api_testing/urls.py:17](file://apps/api_testing/urls.py#L17)
- [apps/api_testing/views.py:231-278](file://apps/api_testing/views.py#L231-L278)

### 3) 接口管理（ApiRequest）
- 列表与过滤：GET /api-testing/requests/
- 创建：POST /api-testing/requests/
- 详情：GET /api-testing/requests/{id}/
- 更新：PUT /api-testing/requests/{id}/
- 删除：DELETE /api-testing/requests/{id}/
- 执行：POST /api-testing/requests/{id}/execute/
  - 请求体：environment_id、params、headers、body、method、url、assertions
  - 响应：包含断言结果的历史记录

章节来源
- [apps/api_testing/urls.py:18](file://apps/api_testing/urls.py#L18)
- [apps/api_testing/views.py:280-552](file://apps/api_testing/views.py#L280-L552)

### 4) 环境管理（Environment）
- 列表与过滤：GET /api-testing/environments/
- 创建：POST /api-testing/environments/
- 详情：GET /api-testing/environments/{id}/
- 更新：PUT /api-testing/environments/{id}/
- 删除：DELETE /api-testing/environments/{id}/
- 激活：POST /api-testing/environments/{id}/activate/

章节来源
- [apps/api_testing/urls.py:19](file://apps/api_testing/urls.py#L19)
- [apps/api_testing/views.py:554-626](file://apps/api_testing/views.py#L554-L626)

### 5) 请求历史（RequestHistory）
- 列表与过滤：GET /api-testing/histories/
- 批量删除：POST /api-testing/histories/batch-delete/
  - 请求体：ids（数组）

章节来源
- [apps/api_testing/urls.py:20](file://apps/api_testing/urls.py#L20)
- [apps/api_testing/views.py:628-664](file://apps/api_testing/views.py#L628-L664)

### 6) 测试套件（TestSuite）
- 列表与过滤：GET /api-testing/test-suites/
- 创建：POST /api-testing/test-suites/
- 详情：GET /api-testing/test-suites/{id}/
- 更新：PUT /api-testing/test-suites/{id}/
- 删除：DELETE /api-testing/test-suites/{id}/
- 执行：POST /api-testing/test-suites/{id}/execute/

章节来源
- [apps/api_testing/urls.py:21](file://apps/api_testing/urls.py#L21)
- [apps/api_testing/views.py:666-807](file://apps/api_testing/views.py#L666-L807)

### 7) 定时任务（ScheduledTask）
- 列表与过滤：GET /api-testing/scheduled-tasks/
- 创建：POST /api-testing/scheduled-tasks/
- 详情：GET /api-testing/scheduled-tasks/{id}/
- 更新：PUT /api-testing/scheduled-tasks/{id}/
- 删除：DELETE /api-testing/scheduled-tasks/{id}/

章节来源
- [apps/api_testing/urls.py:25](file://apps/api_testing/urls.py#L25)
- [apps/api_testing/views.py:808-1100](file://apps/api_testing/views.py#L808-L1100)

### 8) 通知日志（NotificationLog）
- 列表与过滤：GET /api-testing/notification-logs/

章节来源
- [apps/api_testing/urls.py:27](file://apps/api_testing/urls.py#L27)
- [apps/api_testing/serializers.py:447-526](file://apps/api_testing/serializers.py#L447-L526)

### 9) 任务通知设置（TaskNotificationSetting）
- 列表与过滤：GET /api-testing/task-notification-settings/
- 详情：GET /api-testing/task-notification-settings/{id}/

章节来源
- [apps/api_testing/urls.py:28](file://apps/api_testing/urls.py#L28)
- [apps/api_testing/serializers.py:528-560](file://apps/api_testing/serializers.py#L528-L560)

### 10) 操作日志（OperationLog）
- 列表与过滤：GET /api-testing/operation-logs/

章节来源
- [apps/api_testing/urls.py:29](file://apps/api_testing/urls.py#L29)
- [apps/api_testing/serializers.py:792-800](file://apps/api_testing/serializers.py#L792-L800)

### 11) 仪表盘统计（Dashboard）
- 统计：GET /api-testing/dashboard/stats/

章节来源
- [apps/api_testing/urls.py:15](file://apps/api_testing/urls.py#L15)
- [apps/api_testing/views.py:2353-2391](file://apps/api_testing/views.py#L2353-L2391)

### 12) AI 服务配置（AIServiceConfig）
- 列表与过滤：GET /api-testing/ai-service-configs/
- 连接测试：POST /api-testing/ai-service-configs/test_connection/
- 参数描述补全：POST /api-testing/ai-service-configs/complete_parameter_descriptions/
- 模拟数据生成：POST /api-testing/ai-service-configs/generate_mock_data/
- 参数命名规范化：POST /api-testing/ai-service-configs/normalize_parameter_names/
- API 文档提取：POST /api-testing/ai-service-configs/extract_documentation/

章节来源
- [apps/api_testing/urls.py:30](file://apps/api_testing/urls.py#L30)
- [apps/api_testing/views.py:2394-2792](file://apps/api_testing/views.py#L2394-L2792)

### 断言类型与执行流程（概念性说明）
- 断言类型：状态码、响应时间、包含关系、JSONPath、响应头、完全相等
- 执行流程：请求 -> 变量解析 -> 发送请求 -> 执行断言 -> 生成历史记录

```mermaid
flowchart TD
Start(["开始"]) --> ParseEnv["解析环境变量"]
ParseEnv --> BuildReq["构建请求(头/参数/体)"]
BuildReq --> Send["发送HTTP请求"]
Send --> Assert["执行断言"]
Assert --> Save["保存请求历史"]
Save --> End(["结束"])
```

图表来源
- [apps/api_testing/utils.py:8-106](file://apps/api_testing/utils.py#L8-L106)
- [apps/api_testing/views.py:352-516](file://apps/api_testing/views.py#L352-L516)