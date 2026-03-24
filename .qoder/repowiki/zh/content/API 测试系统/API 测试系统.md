# API 测试系统

<cite>
**本文档引用的文件**
- [apps/api_testing/models.py](file://apps/api_testing/models.py)
- [apps/api_testing/views.py](file://apps/api_testing/views.py)
- [apps/api_testing/serializers.py](file://apps/api_testing/serializers.py)
- [apps/api_testing/utils.py](file://apps/api_testing/utils.py)
- [apps/api_testing/urls.py](file://apps/api_testing/urls.py)
- [apps/api_testing/operation_logger.py](file://apps/api_testing/operation_logger.py)
- [apps/api_testing/variable_resolver.py](file://apps/api_testing/variable_resolver.py)
- [apps/core/variable_resolver.py](file://apps/core/variable_resolver.py)
- [frontend/src/api/api-testing.js](file://frontend/src/api/api-testing.js)
- [frontend/src/views/api-testing/components/EnvironmentTable.vue](file://frontend/src/views/api-testing/components/EnvironmentTable.vue)
- [frontend/src/views/api-testing/components/HistoryTable.vue](file://frontend/src/views/api-testing/components/HistoryTable.vue)
- [backend/settings.py](file://backend/settings.py)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖分析](#依赖分析)
7. [性能考虑](#性能考虑)
8. [故障排除指南](#故障排除指南)
9. [结论](#结论)
10. [附录](#附录)

## 简介
本文件为 API 测试系统的技术文档，面向开发者与测试工程师，系统性阐述接口管理、环境变量配置、请求历史追踪、测试套件设计、定时任务与通知、以及 Allure 报告集成等能力。系统采用前后端分离架构：后端基于 Django + Django REST Framework，前端基于 Vue 3 + Element Plus，通过统一的 REST 接口提供 API 测试全流程能力。

## 项目结构
后端模块集中在 apps/api_testing，包含模型、视图、序列化器、工具与路由；前端位于 frontend，提供环境变量、请求历史等可视化组件；settings.py 统一配置了认证、CORS、Celery、Channels、邮件等基础设施。

```mermaid
graph TB
subgraph "后端"
M["模型<br/>models.py"]
V["视图<br/>views.py"]
S["序列化器<br/>serializers.py"]
U["工具<br/>utils.py"]
R["路由<br/>urls.py"]
O["操作日志<br/>operation_logger.py"]
VR["变量解析器(旧)<br/>variable_resolver.py"]
CVR["统一变量解析器<br/>apps/core/variable_resolver.py"]
end
subgraph "前端"
FE_API["API封装<br/>frontend/src/api/api-testing.js"]
ENV_COMP["环境表格组件<br/>EnvironmentTable.vue"]
HIS_COMP["历史表格组件<br/>HistoryTable.vue"]
end
subgraph "配置"
SET["Django设置<br/>backend/settings.py"]
end
FE_API --> V
ENV_COMP --> FE_API
HIS_COMP --> FE_API
V --> M
V --> S
V --> U
V --> O
V --> VR
U --> CVR
R --> V
SET --> V
```

**图表来源**
- [apps/api_testing/models.py](file://apps/api_testing/models.py)
- [apps/api_testing/views.py](file://apps/api_testing/views.py)
- [apps/api_testing/serializers.py](file://apps/api_testing/serializers.py)
- [apps/api_testing/utils.py](file://apps/api_testing/utils.py)
- [apps/api_testing/urls.py](file://apps/api_testing/urls.py)
- [apps/api_testing/operation_logger.py](file://apps/api_testing/operation_logger.py)
- [apps/api_testing/variable_resolver.py](file://apps/api_testing/variable_resolver.py)
- [apps/core/variable_resolver.py](file://apps/core/variable_resolver.py)
- [frontend/src/api/api-testing.js](file://frontend/src/api/api-testing.js)
- [frontend/src/views/api-testing/components/EnvironmentTable.vue](file://frontend/src/views/api-testing/components/EnvironmentTable.vue)
- [frontend/src/views/api-testing/components/HistoryTable.vue](file://frontend/src/views/api-testing/components/HistoryTable.vue)
- [backend/settings.py](file://backend/settings.py)

**章节来源**
- [apps/api_testing/urls.py](file://apps/api_testing/urls.py)
- [backend/settings.py](file://backend/settings.py)

## 核心组件
- 项目与集合：支持树形结构的 API 项目与集合管理，便于按模块组织接口。
- 接口管理：支持 HTTP/ WebSocket 接口定义、请求方法、URL、请求头、URL 参数、请求体、认证、前置/后置脚本、断言等。
- 环境变量：支持全局与局部环境变量，激活切换、变量替换与动态函数解析。
- 请求历史：记录每次执行的请求数据、响应数据、状态码、响应时间、断言结果与错误信息。
- 测试套件：支持批量执行、断言配置、执行顺序控制、环境绑定。
- 定时任务：支持 Cron 表达式、固定间隔、单次执行，带通知配置与执行日志。
- 操作日志：记录用户对项目、集合、接口、套件、环境、任务、执行等的操作。
- Allure 报告：通过媒体目录与前端报告视图集成 Allure 结果与报告。

**章节来源**
- [apps/api_testing/models.py](file://apps/api_testing/models.py)
- [apps/api_testing/views.py](file://apps/api_testing/views.py)
- [apps/api_testing/serializers.py](file://apps/api_testing/serializers.py)
- [apps/api_testing/utils.py](file://apps/api_testing/utils.py)
- [apps/api_testing/operation_logger.py](file://apps/api_testing/operation_logger.py)

## 架构总览
系统采用“前端组件 + API 封装 + 后端视图/模型”的分层架构。前端通过统一 API 封装访问后端，后端通过视图集提供 CRUD 与执行动作，序列化器负责数据校验与展示，工具模块封装断言与变量解析，模型定义数据结构与关系。

```mermaid
sequenceDiagram
participant FE as "前端组件"
participant API as "API封装"
participant View as "视图集"
participant Ser as "序列化器"
participant Util as "工具模块"
participant DB as "数据库"
FE->>API : 发起请求(如执行接口/查询历史)
API->>View : 调用REST接口
View->>Ser : 序列化/反序列化
View->>Util : 断言/变量解析/执行
Util->>DB : 读写请求历史/执行记录
View-->>API : 返回结果
API-->>FE : 呈现数据/状态
```

**图表来源**
- [frontend/src/api/api-testing.js](file://frontend/src/api/api-testing.js)
- [apps/api_testing/views.py](file://apps/api_testing/views.py)
- [apps/api_testing/serializers.py](file://apps/api_testing/serializers.py)
- [apps/api_testing/utils.py](file://apps/api_testing/utils.py)
- [apps/api_testing/models.py](file://apps/api_testing/models.py)

## 详细组件分析

### 项目与集合管理
- 项目模型包含项目类型（HTTP/WebSocket）、状态、成员、负责人等。
- 集合模型支持父子关系与排序，形成树形结构，便于组织接口。
- 视图集提供权限过滤（仅可见本人项目），并记录操作日志。

```mermaid
classDiagram
class ApiProject {
+名称
+类型
+状态
+成员
+负责人
}
class ApiCollection {
+名称
+父级集合
+排序
+项目
}
ApiProject "1" --> "多" ApiCollection : "包含"
```

**图表来源**
- [apps/api_testing/models.py](file://apps/api_testing/models.py)

**章节来源**
- [apps/api_testing/models.py](file://apps/api_testing/models.py)
- [apps/api_testing/views.py](file://apps/api_testing/views.py)

### 接口管理与执行
- 接口模型支持 HTTP 方法、URL、请求头、URL 参数、请求体、认证、断言、前置/后置脚本等。
- 执行接口时，支持环境变量替换与动态函数解析，断言结果回传，并持久化请求历史。
- 支持数组格式与对象格式的请求头，兼容性强。

```mermaid
sequenceDiagram
participant FE as "前端"
participant View as "ApiRequestViewSet"
participant Env as "Environment"
participant Var as "VariableResolver"
participant Req as "requests"
participant Hist as "RequestHistory"
FE->>View : POST /requests/{id}/execute/
View->>Env : 读取环境变量
View->>Var : 变量替换/动态函数解析
View->>Req : 发送HTTP请求
Req-->>View : 响应
View->>View : 执行断言
View->>Hist : 写入历史记录
View-->>FE : 返回历史+断言结果
```

**图表来源**
- [apps/api_testing/views.py](file://apps/api_testing/views.py)
- [apps/api_testing/utils.py](file://apps/api_testing/utils.py)
- [apps/core/variable_resolver.py](file://apps/core/variable_resolver.py)

**章节来源**
- [apps/api_testing/views.py](file://apps/api_testing/views.py)
- [apps/api_testing/utils.py](file://apps/api_testing/utils.py)
- [apps/core/variable_resolver.py](file://apps/core/variable_resolver.py)

### 环境变量系统
- 支持全局与局部环境变量，激活同一项目下仅允许一个环境处于激活状态。
- 变量存储为键值对，支持初始值与当前值；前端以表格形式展示与编辑。
- 变量替换流程：先替换环境变量，再解析动态函数表达式。

```mermaid
flowchart TD
Start(["开始"]) --> LoadEnv["加载环境变量"]
LoadEnv --> ReplaceVars["替换{{var}}占位符"]
ReplaceVars --> ResolveFunc["解析${func(args)}动态函数"]
ResolveFunc --> ApplyHeaders["应用到请求头/参数/体"]
ApplyHeaders --> End(["结束"])
```

**图表来源**
- [apps/api_testing/views.py](file://apps/api_testing/views.py)
- [apps/api_testing/utils.py](file://apps/api_testing/utils.py)
- [apps/core/variable_resolver.py](file://apps/core/variable_resolver.py)

**章节来源**
- [apps/api_testing/views.py](file://apps/api_testing/views.py)
- [apps/api_testing/serializers.py](file://apps/api_testing/serializers.py)
- [frontend/src/views/api-testing/components/EnvironmentTable.vue](file://frontend/src/views/api-testing/components/EnvironmentTable.vue)

### 请求历史追踪
- 历史记录包含请求数据、响应数据、状态码、响应时间、断言结果、错误信息、执行者与时间。
- 支持分页、筛选与批量删除，前端以表格形式展示与操作。

```mermaid
classDiagram
class RequestHistory {
+请求
+环境
+请求数据
+响应数据
+状态码
+响应时间
+断言结果
+执行者
+执行时间
}
```

**图表来源**
- [apps/api_testing/models.py](file://apps/api_testing/models.py)

**章节来源**
- [apps/api_testing/models.py](file://apps/api_testing/models.py)
- [apps/api_testing/views.py](file://apps/api_testing/views.py)
- [frontend/src/views/api-testing/components/HistoryTable.vue](file://frontend/src/views/api-testing/components/HistoryTable.vue)

### 测试套件设计
- 测试套件可绑定项目与环境，包含多个接口请求，支持执行顺序与断言。
- 执行流程：逐条执行请求，收集断言结果与响应数据，更新执行记录与历史。

```mermaid
sequenceDiagram
participant FE as "前端"
participant View as "TestSuiteViewSet"
participant Exec as "TestExecution"
participant SuiteReq as "TestSuiteRequest"
participant Req as "requests"
participant Hist as "RequestHistory"
FE->>View : POST /test-suites/{id}/execute/
View->>Exec : 创建执行记录(运行中)
View->>SuiteReq : 读取启用的请求(按序)
loop 遍历请求
View->>Req : 发送HTTP请求
Req-->>View : 响应
View->>Hist : 写入历史
end
View->>Exec : 更新状态/统计
View-->>FE : 返回执行结果
```

**图表来源**
- [apps/api_testing/views.py](file://apps/api_testing/views.py)
- [apps/api_testing/utils.py](file://apps/api_testing/utils.py)

**章节来源**
- [apps/api_testing/views.py](file://apps/api_testing/views.py)
- [apps/api_testing/utils.py](file://apps/api_testing/utils.py)

### 定时任务系统
- 支持任务类型（测试套件/接口）、触发器类型（Cron/间隔/单次）、状态管理、下次运行时间计算。
- 通知配置：支持邮箱与 Webhook 机器人，可按成功/失败/超时/错误开关。
- 执行日志：记录每次任务执行的开始/结束时间、耗时、结果与错误。

```mermaid
classDiagram
class ScheduledTask {
+任务类型
+触发器类型
+Cron表达式
+间隔秒数
+执行时间
+状态
+下次运行时间
+通知配置
}
class TaskExecutionLog {
+任务
+状态
+开始/结束时间
+耗时
+结果
+错误
}
class TaskNotificationSetting {
+通知类型
+启用开关
+通知配置
}
ScheduledTask "1" --> "多" TaskExecutionLog : "执行日志"
ScheduledTask "1" --> "1" TaskNotificationSetting : "通知设置"
```

**图表来源**
- [apps/api_testing/models.py](file://apps/api_testing/models.py)

**章节来源**
- [apps/api_testing/models.py](file://apps/api_testing/models.py)
- [apps/api_testing/serializers.py](file://apps/api_testing/serializers.py)

### Allure 测试报告集成
- 后端媒体目录中提供 allure 结果与报告静态资源路径，前端可直接访问。
- 建议在 CI/CD 中生成 Allure 结果并上传至媒体目录，前端通过路由访问报告。

**章节来源**
- [backend/settings.py](file://backend/settings.py)

## 依赖分析
- 后端依赖：Django、DRF、MySQL、Redis（Celery/Channels）、CORS、JWT、drf-spectacular。
- 变量解析：统一解析器位于 core 模块，api_testing 的旧解析器仅作兼容。
- 前端依赖：Vue 3、Element Plus、Axios 封装，组件化展示环境变量与请求历史。

```mermaid
graph LR
FE["前端"] --> API["API封装"]
API --> DRF["Django REST Framework"]
DRF --> DJ["Django"]
DJ --> MySQL["MySQL"]
DJ --> Redis["Redis(Celery/Channels)"]
DJ --> JWT["JWT"]
DJ --> CORS["CORS"]
```

**图表来源**
- [backend/settings.py](file://backend/settings.py)
- [frontend/src/api/api-testing.js](file://frontend/src/api/api-testing.js)

**章节来源**
- [backend/settings.py](file://backend/settings.py)

## 性能考虑
- 请求执行超时控制：接口执行默认 30 秒超时，避免阻塞。
- 断言执行：JSONPath 等断言依赖第三方库，需注意缺失依赖时的降级与错误提示。
- 分页与筛选：历史记录与列表接口均支持分页与过滤，建议前端合理设置 page_size 与筛选条件。
- 变量解析：动态函数解析在高并发场景下可能带来开销，建议减少复杂表达式与频繁调用。

[本节为通用指导，无需特定文件引用]

## 故障排除指南
- 断言失败：查看断言结果与错误信息，确认 JSONPath 表达式、响应头键名与期望值。
- 环境变量未生效：确认环境处于激活状态、作用域匹配、变量键名一致。
- 请求历史异常：检查错误信息字段，定位网络/超时/认证等问题。
- 定时任务未执行：核对触发器类型与表达式、任务状态、下次运行时间与通知配置。

**章节来源**
- [apps/api_testing/utils.py](file://apps/api_testing/utils.py)
- [apps/api_testing/views.py](file://apps/api_testing/views.py)
- [apps/api_testing/models.py](file://apps/api_testing/models.py)

## 结论
本系统提供了完善的 API 测试能力：从接口与集合的树形组织，到环境变量与动态函数的灵活替换，再到测试套件与定时任务的自动化执行与通知，辅以 Allure 报告与历史追踪，满足从日常调试到持续集成的多种场景。建议在实际使用中结合项目规模与团队流程，合理配置环境变量与断言策略，充分利用历史与报告进行质量度量与回归保障。

[本节为总结性内容，无需特定文件引用]

## 附录

### API 路由概览
- 项目：/api-testing/projects/
- 集合：/api-testing/collections/
- 接口：/api-testing/requests/
- 环境：/api-testing/environments/
- 历史：/api-testing/histories/
- 测试套件：/api-testing/test-suites/
- 定时任务：/api-testing/scheduled-tasks/
- 通知日志：/api-testing/notification-logs/

**章节来源**
- [apps/api_testing/urls.py](file://apps/api_testing/urls.py)

### 前端 API 封装要点
- 统一封装 GET/POST/PATCH/DELETE 请求，便于组件复用。
- 提供执行接口、批量删除历史、获取执行结果等常用方法。

**章节来源**
- [frontend/src/api/api-testing.js](file://frontend/src/api/api-testing.js)