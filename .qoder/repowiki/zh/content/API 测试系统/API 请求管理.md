# API 请求管理

<cite>
**本文档引用的文件**
- [apps/api_testing/models.py](file://apps/api_testing/models.py)
- [apps/api_testing/views.py](file://apps/api_testing/views.py)
- [apps/api_testing/serializers.py](file://apps/api_testing/serializers.py)
- [apps/api_testing/utils.py](file://apps/api_testing/utils.py)
- [apps/api_testing/variable_resolver.py](file://apps/api_testing/variable_resolver.py)
- [apps/core/variable_resolver.py](file://apps/core/variable_resolver.py)
- [frontend/src/views/api-testing/InterfaceManagement.vue](file://frontend/src/views/api-testing/InterfaceManagement.vue)
- [frontend/src/views/api-testing/components/EnvironmentTable.vue](file://frontend/src/views/api-testing/components/EnvironmentTable.vue)
- [frontend/src/views/api-testing/components/HistoryTable.vue](file://frontend/src/views/api-testing/components/HistoryTable.vue)
- [frontend/src/views/api-testing/components/KeyValueEditor.vue](file://frontend/src/views/api-testing/components/KeyValueEditor.vue)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖关系分析](#依赖关系分析)
7. [性能考虑](#性能考虑)
8. [故障排除指南](#故障排除指南)
9. [结论](#结论)
10. [附录](#附录)

## 简介
本文件面向 API 请求管理功能，围绕 ApiRequest 模型及其周边组件，系统性阐述以下主题：
- ApiRequest 模型的设计与字段语义
- 请求类型（HTTP/WebSocket）与 HTTP 方法支持
- URL 构建、请求头、URL 参数、请求体、认证信息的配置
- 预请求脚本与后请求脚本的执行机制与使用场景
- 断言规则的配置方式与验证逻辑
- 请求排序机制与执行顺序控制
- 请求模板与批量操作能力
- 实际配置示例与调试技巧

## 项目结构
API 请求管理功能主要由后端 Django 应用与前端 Vue 组件协同实现：
- 后端应用：apps/api_testing
  - models.py：定义 ApiRequest、环境、历史、测试套件、定时任务等模型
  - views.py：提供请求执行、环境管理、历史查询、套件执行等接口
  - serializers.py：序列化器，负责前后端数据格式转换
  - utils.py：断言执行、批量请求执行等通用工具
  - variable_resolver.py：变量解析器（兼容层）
  - apps/core/variable_resolver.py：统一变量解析器（核心实现）
- 前端应用：frontend/src/views/api-testing
  - InterfaceManagement.vue：接口管理主界面，支持 HTTP/WebSocket 请求配置与执行
  - components/EnvironmentTable.vue：环境变量表格组件
  - components/HistoryTable.vue：请求历史表格组件
  - components/KeyValueEditor.vue：键值对编辑器，支持动态变量插入与数据工厂引用

```mermaid
graph TB
subgraph "后端 Django 应用"
M["models.py<br/>ApiRequest/环境/历史/套件/定时任务"]
V["views.py<br/>请求执行/环境/历史/套件"]
S["serializers.py<br/>序列化器"]
U["utils.py<br/>断言/批量执行"]
VR1["apps/api_testing/variable_resolver.py<br/>兼容层"]
VR2["apps/core/variable_resolver.py<br/>统一变量解析器"]
end
subgraph "前端 Vue 组件"
IM["InterfaceManagement.vue<br/>接口管理界面"]
ET["EnvironmentTable.vue<br/>环境变量表格"]
HT["HistoryTable.vue<br/>请求历史表格"]
KE["KeyValueEditor.vue<br/>键值对编辑器"]
end
IM --> V
IM --> S
IM --> U
IM --> VR2
ET --> V
HT --> V
KE --> IM
```

图表来源
- [apps/api_testing/models.py:65-110](file://apps/api_testing/models.py#L65-L110)
- [apps/api_testing/views.py:280-516](file://apps/api_testing/views.py#L280-L516)
- [apps/api_testing/serializers.py:93-123](file://apps/api_testing/serializers.py#L93-L123)
- [apps/api_testing/utils.py:8-105](file://apps/api_testing/utils.py#L8-L105)
- [apps/api_testing/variable_resolver.py:1-8](file://apps/api_testing/variable_resolver.py#L1-L8)
- [apps/core/variable_resolver.py:27-120](file://apps/core/variable_resolver.py#L27-L120)
- [frontend/src/views/api-testing/InterfaceManagement.vue:1-120](file://frontend/src/views/api-testing/InterfaceManagement.vue#L1-L120)
- [frontend/src/views/api-testing/components/EnvironmentTable.vue:1-60](file://frontend/src/views/api-testing/components/EnvironmentTable.vue#L1-L60)
- [frontend/src/views/api-testing/components/HistoryTable.vue:1-60](file://frontend/src/views/api-testing/components/HistoryTable.vue#L1-L60)
- [frontend/src/views/api-testing/components/KeyValueEditor.vue:1-60](file://frontend/src/views/api-testing/components/KeyValueEditor.vue#L1-L60)

章节来源
- [apps/api_testing/models.py:65-110](file://apps/api_testing/models.py#L65-L110)
- [apps/api_testing/views.py:280-516](file://apps/api_testing/views.py#L280-L516)
- [apps/api_testing/serializers.py:93-123](file://apps/api_testing/serializers.py#L93-L123)
- [apps/api_testing/utils.py:8-105](file://apps/api_testing/utils.py#L8-L105)
- [apps/api_testing/variable_resolver.py:1-8](file://apps/api_testing/variable_resolver.py#L1-L8)
- [apps/core/variable_resolver.py:27-120](file://apps/core/variable_resolver.py#L27-L120)
- [frontend/src/views/api-testing/InterfaceManagement.vue:1-120](file://frontend/src/views/api-testing/InterfaceManagement.vue#L1-L120)
- [frontend/src/views/api-testing/components/EnvironmentTable.vue:1-60](file://frontend/src/views/api-testing/components/EnvironmentTable.vue#L1-L60)
- [frontend/src/views/api-testing/components/HistoryTable.vue:1-60](file://frontend/src/views/api-testing/components/HistoryTable.vue#L1-L60)
- [frontend/src/views/api-testing/components/KeyValueEditor.vue:1-60](file://frontend/src/views/api-testing/components/KeyValueEditor.vue#L1-L60)

## 核心组件
- ApiRequest 模型：承载单个 API 请求的全部配置，包括请求类型、HTTP 方法、URL、请求头、URL 参数、请求体、认证信息、预/后请求脚本、断言规则以及排序字段。
- Environment 模型：环境变量，支持全局与局部作用域，可激活一个环境用于请求变量替换。
- RequestHistory 模型：请求执行历史，记录请求数据、响应数据、状态码、响应时间、断言结果与错误信息。
- TestSuite/TestSuiteRequest：测试套件与套件内请求，支持断言与执行顺序控制。
- ScheduledTask：定时任务，支持测试套件或单个请求的定时执行，并具备通知能力。

章节来源
- [apps/api_testing/models.py:65-110](file://apps/api_testing/models.py#L65-L110)
- [apps/api_testing/models.py:112-160](file://apps/api_testing/models.py#L112-L160)
- [apps/api_testing/models.py:162-203](file://apps/api_testing/models.py#L162-L203)
- [apps/api_testing/models.py:239-353](file://apps/api_testing/models.py#L239-L353)

## 架构总览
后端通过 DRF 视图集提供接口，前端通过组件化界面进行交互。请求执行流程如下：

```mermaid
sequenceDiagram
participant FE as "前端界面<br/>InterfaceManagement.vue"
participant API as "DRF 视图<br/>views.py"
participant VAR as "变量解析器<br/>core.variable_resolver"
participant REQ as "HTTP 客户端<br/>requests"
participant ASS as "断言引擎<br/>utils.execute_assertions"
participant DB as "数据库<br/>models.py"
FE->>API : "POST /api-testing/requests/{id}/execute"
API->>VAR : "解析环境变量与动态函数占位符"
VAR-->>API : "返回解析后的文本/对象"
API->>REQ : "构造 headers/params/body 发起请求"
REQ-->>API : "返回响应"
API->>ASS : "执行断言规则"
ASS-->>API : "断言结果"
API->>DB : "写入 RequestHistory"
API-->>FE : "返回执行结果与断言结果"
```

图表来源
- [apps/api_testing/views.py:352-516](file://apps/api_testing/views.py#L352-L516)
- [apps/core/variable_resolver.py:122-151](file://apps/core/variable_resolver.py#L122-L151)
- [apps/api_testing/utils.py:8-105](file://apps/api_testing/utils.py#L8-L105)
- [apps/api_testing/models.py:138-160](file://apps/api_testing/models.py#L138-L160)

章节来源
- [apps/api_testing/views.py:352-516](file://apps/api_testing/views.py#L352-L516)
- [apps/core/variable_resolver.py:122-151](file://apps/core/variable_resolver.py#L122-L151)
- [apps/api_testing/utils.py:8-105](file://apps/api_testing/utils.py#L8-L105)
- [apps/api_testing/models.py:138-160](file://apps/api_testing/models.py#L138-L160)

## 详细组件分析

### ApiRequest 模型设计与字段语义
- 请求类型与方法
  - request_type：HTTP 或 WEBSOCKET
  - method：GET/POST/PUT/DELETE/PATCH/HEAD/OPTIONS
- URL 构建
  - url：支持变量占位符 {{var}} 与动态函数 ${func(args)}
- 请求头与 URL 参数
  - headers：支持数组格式与对象格式；数组格式包含 enabled/key/value/description
  - params：键值对 URL 参数
- 请求体
  - body：包含 type（none/form-data/x-www-form-urlencoded/raw/json）与 data
- 认证信息
  - auth：JSON 格式，用于存储认证相关配置（如 token、签名等）
- 脚本与断言
  - pre_request_script：请求前脚本（JS）
  - post_request_script：请求后脚本（JS）
  - assertions：断言规则数组
- 排序与归属
  - collection：所属集合
  - order：排序字段，影响执行顺序
  - created_by：创建者

```mermaid
classDiagram
class ApiRequest {
+string name
+string description
+string request_type
+string method
+string url
+dict headers
+dict params
+dict body
+dict auth
+string pre_request_script
+string post_request_script
+list assertions
+int order
+ApiCollection collection
+User created_by
}
class Environment {
+string name
+string scope
+dict variables
+bool is_active
+ApiProject project
+User created_by
}
class RequestHistory {
+ApiRequest request
+Environment environment
+dict request_data
+dict response_data
+int status_code
+float response_time
+string error_message
+list assertions_results
+User executed_by
+datetime executed_at
}
ApiRequest "1" --> "many" RequestHistory : "关联"
ApiRequest "1" --> "0..1" ApiCollection : "属于"
Environment "0..*" --> "0..*" RequestHistory : "使用"
```

图表来源
- [apps/api_testing/models.py:65-110](file://apps/api_testing/models.py#L65-L110)
- [apps/api_testing/models.py:112-160](file://apps/api_testing/models.py#L112-L160)
- [apps/api_testing/models.py:138-160](file://apps/api_testing/models.py#L138-L160)

章节来源
- [apps/api_testing/models.py:65-110](file://apps/api_testing/models.py#L65-L110)
- [apps/api_testing/models.py:112-160](file://apps/api_testing/models.py#L112-L160)
- [apps/api_testing/models.py:138-160](file://apps/api_testing/models.py#L138-L160)

### 请求配置详解
- URL 构建
  - 支持 {{var}} 环境变量占位符与 ${func(args)} 动态函数占位符
  - 变量解析在视图层进行，先替换环境变量，再解析动态函数
- 请求头
  - 数组格式：[{key, value, enabled, description}]，仅 enabled=true 的项生效
  - 对象格式：{key: value}
- URL 参数
  - 键值对形式，支持变量与动态函数
- 请求体
  - raw：发送原始字符串
  - json：自动序列化为 JSON
  - form-data/x-www-form-urlencoded：键值对，支持文件上传
- 认证信息
  - 通过 auth 字段配置，建议结合环境变量与动态函数生成 token

章节来源
- [apps/api_testing/views.py:352-516](file://apps/api_testing/views.py#L352-L516)
- [apps/api_testing/views.py:517-552](file://apps/api_testing/views.py#L517-L552)
- [apps/core/variable_resolver.py:122-151](file://apps/core/variable_resolver.py#L122-L151)

### 预请求脚本与后请求脚本
- 预请求脚本（pre_request_script）
  - 在发起请求前执行，适合生成/注入动态数据（如签名、token）
  - 可读取/修改请求的 headers/params/body
- 后请求脚本（post_request_script）
  - 在收到响应后执行，适合提取响应数据、设置环境变量、二次断言
- 执行位置
  - 视图层在请求执行前后分别调用脚本（当前代码未直接执行 JS，但预留字段）

章节来源
- [apps/api_testing/models.py:94-96](file://apps/api_testing/models.py#L94-L96)
- [apps/api_testing/views.py:352-516](file://apps/api_testing/views.py#L352-L516)

### 断言规则配置与验证逻辑
- 断言类型
  - status_code：期望状态码
  - response_time：最大响应时间（毫秒）
  - contains：响应体包含某文本
  - json_path：基于 JSONPath 表达式提取并比较
  - header：响应头值断言
  - equals：响应体完全匹配
- 执行流程
  - 视图层收集 assertions，执行前注入实际响应时间
  - 调用 utils.execute_assertions 执行断言，返回每条断言的通过状态与错误信息

```mermaid
flowchart TD
Start(["开始执行断言"]) --> ForEach["遍历断言规则"]
ForEach --> Type{"断言类型？"}
Type --> |status_code| SC["比较状态码"]
Type --> |response_time| RT["比较响应时间(ms)"]
Type --> |contains| CT["检查文本包含"]
Type --> |json_path| JP["解析JSON并执行JSONPath"]
Type --> |header| HD["读取响应头值"]
Type --> |equals| EQ["完全匹配响应体"]
SC --> Next["记录结果"]
RT --> Next
CT --> Next
JP --> Next
HD --> Next
EQ --> Next
Next --> End(["返回断言结果"])
```

图表来源
- [apps/api_testing/utils.py:8-105](file://apps/api_testing/utils.py#L8-L105)

章节来源
- [apps/api_testing/utils.py:8-105](file://apps/api_testing/utils.py#L8-L105)

### 请求排序机制与执行顺序控制
- ApiRequest.order：影响单个请求在集合内的排序
- TestSuiteRequest.order：测试套件内请求的执行顺序
- 执行时按 order 升序排列，确保稳定的执行顺序

章节来源
- [apps/api_testing/models.py:97-106](file://apps/api_testing/models.py#L97-L106)
- [apps/api_testing/models.py:189-199](file://apps/api_testing/models.py#L189-L199)

### 请求模板与批量操作
- 请求模板
  - 通过 ApiCollection 组织请求，形成“模板化”的集合结构
  - 可在集合层面复用公共配置（如基础 URL、通用头）
- 批量操作
  - 历史记录支持批量删除（后端提供批量删除接口）
  - 套件执行支持批量请求顺序执行与断言汇总

章节来源
- [apps/api_testing/models.py:43-63](file://apps/api_testing/models.py#L43-L63)
- [apps/api_testing/views.py:648-664](file://apps/api_testing/views.py#L648-L664)
- [apps/api_testing/views.py:681-800](file://apps/api_testing/views.py#L681-L800)

### 前端配置界面与交互
- 接口管理界面（HTTP/WebSocket）
  - 支持方法选择、URL 输入、环境选择、发送按钮
  - Params/Headers/Body/Pre-request Script/Tests/Assertions 等标签页
  - WebSocket 模式支持消息类型切换与消息历史展示
- 环境变量表格
  - 展示环境名称、作用域、变量数量、状态与操作
  - 支持查看变量详情、激活环境
- 历史表格
  - 展示请求名称、方法、URL、状态码、响应时间、执行时间与操作
- 键值对编辑器
  - 支持启用/禁用、文件上传、数据工厂引用、动态变量插入

章节来源
- [frontend/src/views/api-testing/InterfaceManagement.vue:120-750](file://frontend/src/views/api-testing/InterfaceManagement.vue#L120-L750)
- [frontend/src/views/api-testing/components/EnvironmentTable.vue:1-104](file://frontend/src/views/api-testing/components/EnvironmentTable.vue#L1-L104)
- [frontend/src/views/api-testing/components/HistoryTable.vue:1-60](file://frontend/src/views/api-testing/components/HistoryTable.vue#L1-L60)
- [frontend/src/views/api-testing/components/KeyValueEditor.vue:1-140](file://frontend/src/views/api-testing/components/KeyValueEditor.vue#L1-L140)

## 依赖关系分析
- 变量解析依赖
  - 后端使用 apps/core/variable_resolver.py 提供统一变量解析能力
  - 兼容层 apps/api_testing/variable_resolver.py 保持向前兼容
- 断言依赖
  - utils.execute_assertions 作为断言执行引擎
- 前后端交互
  - 前端通过 DRF 接口提交请求配置，后端返回断言结果与历史记录

```mermaid
graph LR
VR["core.variable_resolver.py"] --> VIEWS["views.py"]
UTILS["utils.py"] --> VIEWS
MODELS["models.py"] --> VIEWS
VIEWS --> CLIENT["requests"]
VIEWS --> MODELS
FRONT["InterfaceManagement.vue"] --> VIEWS
```

图表来源
- [apps/core/variable_resolver.py:27-120](file://apps/core/variable_resolver.py#L27-L120)
- [apps/api_testing/views.py:352-516](file://apps/api_testing/views.py#L352-L516)
- [apps/api_testing/utils.py:8-105](file://apps/api_testing/utils.py#L8-L105)
- [apps/api_testing/models.py:65-110](file://apps/api_testing/models.py#L65-L110)
- [frontend/src/views/api-testing/InterfaceManagement.vue:1-120](file://frontend/src/views/api-testing/InterfaceManagement.vue#L1-L120)

章节来源
- [apps/core/variable_resolver.py:27-120](file://apps/core/variable_resolver.py#L27-L120)
- [apps/api_testing/views.py:352-516](file://apps/api_testing/views.py#L352-L516)
- [apps/api_testing/utils.py:8-105](file://apps/api_testing/utils.py#L8-L105)
- [apps/api_testing/models.py:65-110](file://apps/api_testing/models.py#L65-L110)
- [frontend/src/views/api-testing/InterfaceManagement.vue:1-120](file://frontend/src/views/api-testing/InterfaceManagement.vue#L1-L120)

## 性能考虑
- 请求超时：请求执行设置超时时间为 30 秒，避免阻塞
- 断言执行：JSONPath 断言需解析响应体，建议仅在必要时使用
- 变量解析：动态函数解析可能带来额外开销，建议合理使用
- 历史记录：批量删除与分页查询有助于提升历史浏览性能

章节来源
- [apps/api_testing/views.py:434-451](file://apps/api_testing/views.py#L434-L451)
- [apps/api_testing/utils.py:49-83](file://apps/api_testing/utils.py#L49-L83)

## 故障排除指南
- 断言失败
  - 检查断言类型与期望值是否正确
  - 对于 JSONPath 断言，确认响应 Content-Type 为 application/json 且表达式有效
- 响应时间断言
  - 确认断言中注入的实际响应时间是否符合预期
- 环境变量未生效
  - 确认环境处于激活状态，且变量名与占位符一致
- WebSocket 连接问题
  - 检查 URL 与消息类型配置，查看消息历史记录定位问题

章节来源
- [apps/api_testing/utils.py:8-105](file://apps/api_testing/utils.py#L8-L105)
- [apps/api_testing/views.py:352-516](file://apps/api_testing/views.py#L352-L516)
- [frontend/src/views/api-testing/InterfaceManagement.vue:570-657](file://frontend/src/views/api-testing/InterfaceManagement.vue#L570-L657)

## 结论
本功能以 ApiRequest 模型为核心，结合环境变量、断言引擎与统一变量解析器，提供了完善的 HTTP/WebSocket 请求管理能力。前端界面直观易用，支持丰富的配置与调试功能。通过测试套件与定时任务，可实现自动化与持续集成场景下的稳定执行。

## 附录

### 实际配置示例与调试技巧
- 示例一：基础 GET 请求
  - URL：https://example.com/api/users/{{user_id}}
  - Headers：Authorization: Bearer {{token}}
  - Params：page=1&limit=10
  - 断言：status_code=200
- 示例二：POST JSON 请求
  - Body：type=json，data 为对象
  - 断言：contains=success 或 json_path=$.code
- 示例三：WebSocket 请求
  - 在 WebSocket 标签页输入消息，查看消息历史
- 调试技巧
  - 使用断言结果面板核对期望/实际值
  - 利用变量助手插入动态函数占位符
  - 通过历史记录重放请求，定位问题

章节来源
- [apps/api_testing/views.py:352-516](file://apps/api_testing/views.py#L352-L516)
- [apps/api_testing/utils.py:8-105](file://apps/api_testing/utils.py#L8-L105)
- [frontend/src/views/api-testing/InterfaceManagement.vue:300-750](file://frontend/src/views/api-testing/InterfaceManagement.vue#L300-L750)
- [frontend/src/views/api-testing/components/KeyValueEditor.vue:180-335](file://frontend/src/views/api-testing/components/KeyValueEditor.vue#L180-L335)