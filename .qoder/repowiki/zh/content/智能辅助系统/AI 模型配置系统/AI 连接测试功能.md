# AI 连接测试功能

<cite>
**本文引用的文件**
- [apps/requirement_analysis/ai_models.py](file://apps/requirement_analysis/ai_models.py)
- [apps/requirement_analysis/views.py](file://apps/requirement_analysis/views.py)
- [apps/requirement_analysis/models.py](file://apps/requirement_analysis/models.py)
- [apps/requirement_analysis/urls.py](file://apps/requirement_analysis/urls.py)
- [apps/requirement_analysis/serializers.py](file://apps/requirement_analysis/serializers.py)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖分析](#依赖分析)
7. [性能考虑](#性能考虑)
8. [故障排查指南](#故障排查指南)
9. [结论](#结论)
10. [附录](#附录)

## 简介
本文件面向“AI 连接测试功能”的技术文档，聚焦于 AIModelService 中的异步 API 调用实现与连接测试流程。重点解释：
- call_openai_compatible_api 方法的错误处理机制、超时设置、异常类型区分与处理策略
- 连接测试的实现流程（HTTP 状态码检查、异常捕获、错误信息格式化）
- 不同异常类型的处理方式（如 HTTPStatusError、TimeoutException 等）
- 使用指南（连通性验证、性能测试、错误诊断）
- 常见连接问题的排查方法与解决方案

## 项目结构
AI 连接测试功能位于需求分析子系统中，涉及模型、服务、视图、序列化器与路由配置：
- 模型层：AIModelConfig 存储模型提供商、Base URL、API Key、模型名称与推理参数
- 服务层：AIModelService 提供异步 OpenAI 兼容 API 调用能力
- 视图层：AIModelConfigViewSet.test_connection 实现连接测试接口
- 序列化器：AIModelConfigSerializer 提供配置的读写与掩码展示
- 路由：DRF 路由注册 AIModelConfigViewSet

```mermaid
graph TB
subgraph "需求分析子系统"
M["AIModelConfig 模型"]
S["AIModelService 服务"]
V["AIModelConfigViewSet 视图"]
U["URL 路由"]
Ser["AIModelConfigSerializer 序列化器"]
end
V --> S
V --> M
V --> Ser
U --> V
```

**图表来源**
- [apps/requirement_analysis/urls.py:19-30](file://apps/requirement_analysis/urls.py#L19-L30)
- [apps/requirement_analysis/views.py:904-1008](file://apps/requirement_analysis/views.py#L904-L1008)
- [apps/requirement_analysis/ai_models.py:138-250](file://apps/requirement_analysis/ai_models.py#L138-L250)
- [apps/requirement_analysis/models.py:199-247](file://apps/requirement_analysis/models.py#L199-L247)
- [apps/requirement_analysis/serializers.py:159-200](file://apps/requirement_analysis/serializers.py#L159-L200)

**章节来源**
- [apps/requirement_analysis/urls.py:19-30](file://apps/requirement_analysis/urls.py#L19-L30)
- [apps/requirement_analysis/views.py:904-1008](file://apps/requirement_analysis/views.py#L904-L1008)
- [apps/requirement_analysis/ai_models.py:138-250](file://apps/requirement_analysis/ai_models.py#L138-L250)
- [apps/requirement_analysis/models.py:199-247](file://apps/requirement_analysis/models.py#L199-L247)
- [apps/requirement_analysis/serializers.py:159-200](file://apps/requirement_analysis/serializers.py#L159-L200)

## 核心组件
- AIModelConfig：存储模型配置（提供商类型、Base URL、API Key、模型名、推理参数等）
- AIModelService：提供异步 OpenAI 兼容 API 调用，包含错误处理、超时与 URL 智能补全
- AIModelConfigViewSet.test_connection：对外暴露连接测试接口，封装事件循环与超时控制
- AIModelConfigSerializer：提供配置读写、API Key 掩码展示

**章节来源**
- [apps/requirement_analysis/models.py:199-247](file://apps/requirement_analysis/models.py#L199-L247)
- [apps/requirement_analysis/ai_models.py:138-250](file://apps/requirement_analysis/ai_models.py#L138-L250)
- [apps/requirement_analysis/views.py:932-1008](file://apps/requirement_analysis/views.py#L932-L1008)
- [apps/requirement_analysis/serializers.py:159-200](file://apps/requirement_analysis/serializers.py#L159-L200)

## 架构总览
下图展示了连接测试从视图到服务再到外部 API 的调用链路与异常处理：

```mermaid
sequenceDiagram
participant C as "客户端"
participant V as "AIModelConfigViewSet.test_connection"
participant L as "事件循环"
participant S as "AIModelService.call_openai_compatible_api"
participant H as "httpx.AsyncClient"
participant API as "第三方AI服务"
C->>V : "POST /api/requirement_analysis/ai-models/{id}/test_connection"
V->>L : "创建事件循环并设置"
V->>S : "调用异步API带60秒超时"
S->>H : "构造请求头与JSON负载"
S->>H : "POST 到智能补全后的URL"
H->>API : "发送请求"
API-->>H : "返回响应200 或 错误"
H-->>S : "返回响应对象"
alt "状态码非200"
S->>S : "raise_for_status 抛出HTTPStatusError"
S-->>V : "抛出异常"
V->>V : "捕获并返回失败信息"
else "超时"
S-->>V : "抛出TimeoutException"
V->>V : "捕获asyncio.TimeoutError"
V-->>C : "返回超时错误"
else "成功"
S-->>V : "返回JSON响应"
V-->>C : "返回成功与第一条回复内容"
end
```

**图表来源**
- [apps/requirement_analysis/views.py:932-1008](file://apps/requirement_analysis/views.py#L932-L1008)
- [apps/requirement_analysis/ai_models.py:142-200](file://apps/requirement_analysis/ai_models.py#L142-L200)

## 详细组件分析

### AIModelService.call_openai_compatible_api 异步调用与错误处理
- 请求构建
  - 请求头包含 Authorization（Bearer + API Key）与 Content-Type
  - 请求体包含 model、messages、max_tokens、temperature、top_p、stream=False
  - URL 智能补全：若 base_url 未以 /chat/completions 结尾，则自动补全为 /v1/chat/completions 或 /chat/completions
- 超时设置
  - 使用 httpx.AsyncClient 并设置 timeout=120.0 秒
  - 对长生成任务提供更长的读取超时（见模型层相关实现）
- 错误处理
  - HTTPStatusError：记录状态码与响应体，抛出包含提供商名称与错误详情的异常
  - TimeoutException：记录超时信息，抛出包含提示的异常
  - 其他异常：记录异常类型与消息，抛出包含提供商名称与异常详情的异常
- 返回值
  - 成功时解析 JSON 并返回；失败时由上层视图统一处理

```mermaid
flowchart TD
Start(["进入 call_openai_compatible_api"]) --> BuildHeaders["构建请求头与负载"]
BuildHeaders --> BuildURL["智能补全URL"]
BuildURL --> SendReq["发送POST请求AsyncClient, timeout=120s"]
SendReq --> CheckStatus{"状态码==200?"}
CheckStatus --> |否| RaiseHTTPError["抛出HTTPStatusError"]
CheckStatus --> |是| ParseJSON["解析JSON响应"]
RaiseHTTPError --> HandleHTTPError["记录错误并抛出异常"]
ParseJSON --> ReturnOK["返回响应"]
HandleHTTPError --> End(["结束"])
ReturnOK --> End
```

**图表来源**
- [apps/requirement_analysis/ai_models.py:142-200](file://apps/requirement_analysis/ai_models.py#L142-L200)

**章节来源**
- [apps/requirement_analysis/ai_models.py:142-200](file://apps/requirement_analysis/ai_models.py#L142-L200)

### 连接测试实现流程（视图层）
- 触发入口：AIModelConfigViewSet.test_connection
- 事件循环与超时
  - 新建事件循环并设置
  - 使用 asyncio.wait_for 包装异步调用，设置超时为 60 秒
- 成功路径
  - 解析响应中的 choices[0].message.content 作为简要回复内容
  - 返回 success=True 与 message、response
- 超时路径
  - 捕获 asyncio.TimeoutError，返回 success=False 与超时提示
- 异常路径
  - 捕获其他异常，记录详细堆栈，返回失败信息

```mermaid
sequenceDiagram
participant Client as "客户端"
participant View as "test_connection 视图"
participant Loop as "事件循环"
participant Service as "call_openai_compatible_api"
Client->>View : "POST /ai-models/{id}/test_connection"
View->>Loop : "创建事件循环"
View->>Loop : "wait_for(异步调用, timeout=60s)"
Loop->>Service : "调用异步API"
alt "超时"
Service-->>Loop : "抛出TimeoutException"
Loop-->>View : "TimeoutError"
View-->>Client : "返回超时错误"
else "成功"
Service-->>Loop : "返回响应JSON"
Loop-->>View : "返回结果"
View-->>Client : "返回成功与第一条回复内容"
else "HTTP错误"
Service-->>Loop : "抛出HTTPStatusError"
Loop-->>View : "异常传播"
View-->>Client : "返回失败信息"
end
```

**图表来源**
- [apps/requirement_analysis/views.py:932-1008](file://apps/requirement_analysis/views.py#L932-L1008)

**章节来源**
- [apps/requirement_analysis/views.py:932-1008](file://apps/requirement_analysis/views.py#L932-L1008)

### 异常类型与处理策略
- HTTPStatusError
  - 来自 response.raise_for_status()，记录状态码与响应体
  - 上层服务抛出包含提供商名称与错误详情的异常
  - 视图捕获后统一返回失败信息
- TimeoutException
  - 来自 httpx.AsyncClient 的超时或 asyncio.wait_for 的超时
  - 视图捕获 asyncio.TimeoutError 并返回超时提示
- 其他异常
  - 记录异常类型与消息，视图捕获后返回通用失败信息

**章节来源**
- [apps/requirement_analysis/ai_models.py:186-199](file://apps/requirement_analysis/ai_models.py#L186-L199)
- [apps/requirement_analysis/views.py:973-994](file://apps/requirement_analysis/views.py#L973-L994)

### URL 智能补全与兼容性
- 若 base_url 未以 /chat/completions 结尾：
  - 若以 /v1 结尾，拼接 /chat/completions
  - 否则拼接 /v1/chat/completions
- 若已以 /chat/completions 结尾，直接使用
- 该策略适配多家 OpenAI 兼容服务（如 DeepSeek、通义千问等）

**章节来源**
- [apps/requirement_analysis/ai_models.py:158-169](file://apps/requirement_analysis/ai_models.py#L158-L169)

### API 调用与流式输出（扩展能力）
- 模型层还提供了针对长文档生成的超时配置与流式输出能力（见模型层相关实现），适用于更长的生成任务与流式场景。

**章节来源**
- [apps/requirement_analysis/models.py:483-520](file://apps/requirement_analysis/models.py#L483-L520)

## 依赖分析
- 视图依赖服务与模型
  - AIModelConfigViewSet.test_connection 依赖 AIModelService.call_openai_compatible_api
  - 视图从数据库读取 AIModelConfig 实例
- 服务依赖 httpx 异步客户端
  - 使用 AsyncClient 发送请求，设置超时与关闭 HTTP/2
- 序列化器提供配置读写与 API Key 掩码展示
- 路由将视图注册到 DRF 路由器

```mermaid
graph LR
Views["AIModelConfigViewSet"] --> Service["AIModelService"]
Views --> Model["AIModelConfig"]
Views --> Serializer["AIModelConfigSerializer"]
Service --> Httpx["httpx.AsyncClient"]
Router["DRF 路由器"] --> Views
```

**图表来源**
- [apps/requirement_analysis/views.py:904-1008](file://apps/requirement_analysis/views.py#L904-L1008)
- [apps/requirement_analysis/ai_models.py:138-200](file://apps/requirement_analysis/ai_models.py#L138-L200)
- [apps/requirement_analysis/models.py:199-247](file://apps/requirement_analysis/models.py#L199-L247)
- [apps/requirement_analysis/serializers.py:159-200](file://apps/requirement_analysis/serializers.py#L159-L200)
- [apps/requirement_analysis/urls.py:19-30](file://apps/requirement_analysis/urls.py#L19-L30)

**章节来源**
- [apps/requirement_analysis/views.py:904-1008](file://apps/requirement_analysis/views.py#L904-L1008)
- [apps/requirement_analysis/ai_models.py:138-200](file://apps/requirement_analysis/ai_models.py#L138-L200)
- [apps/requirement_analysis/models.py:199-247](file://apps/requirement_analysis/models.py#L199-L247)
- [apps/requirement_analysis/serializers.py:159-200](file://apps/requirement_analysis/serializers.py#L159-L200)
- [apps/requirement_analysis/urls.py:19-30](file://apps/requirement_analysis/urls.py#L19-L30)

## 性能考虑
- 超时设置
  - 异步调用默认 timeout=120.0 秒，适合较长生成任务
  - 连接测试使用 asyncio.wait_for(timeout=60.0)，确保快速反馈
- HTTP/2 关闭
  - 显式关闭 http2 以提升兼容性
- URL 智能补全减少配置错误带来的重试成本
- 响应解析仅取必要字段（choices[0].message.content），降低处理开销

**章节来源**
- [apps/requirement_analysis/ai_models.py:173-178](file://apps/requirement_analysis/ai_models.py#L173-L178)
- [apps/requirement_analysis/views.py:960-965](file://apps/requirement_analysis/views.py#L960-L965)

## 故障排查指南
- 常见错误与定位
  - HTTPStatusError：检查状态码与响应体，确认 API Key、Base URL、模型名是否正确
  - TimeoutException：检查网络连通性、代理设置、防火墙策略；适当延长超时
  - 其他异常：查看日志中的异常类型与消息，结合 API 提供商文档定位问题
- 连接测试步骤
  - 在配置界面点击“测试连接”
  - 查看返回的成功/失败信息与简要回复内容
  - 如失败，复制错误信息并结合日志进一步排查
- URL 与 API Key 校验
  - 确认 base_url 已正确填写且末尾无多余斜杠
  - 确认 API Key 未被截断或包含隐藏字符
- 提供商差异
  - 不同提供商的鉴权方式与端点可能存在差异，优先使用 OpenAI 兼容端点
  - 若提供商不支持 /v1/chat/completions，需手动填写完整端点

**章节来源**
- [apps/requirement_analysis/ai_models.py:186-199](file://apps/requirement_analysis/ai_models.py#L186-L199)
- [apps/requirement_analysis/views.py:932-1008](file://apps/requirement_analysis/views.py#L932-L1008)

## 结论
AI 连接测试功能通过统一的 OpenAI 兼容 API 调用与严谨的异常处理，实现了对多提供商模型的快速连通性验证。其关键特性包括：
- 异步调用与可控超时
- URL 智能补全与错误信息格式化
- 视图层的事件循环与超时包装
- 明确的异常类型区分与统一返回

这些设计使得连接测试既高效又易于诊断，为后续的测试用例生成与评审奠定了稳定的基础。

## 附录
- 使用指南
  - 连通性验证：在配置界面点击“测试连接”，查看返回的成功/失败信息
  - 性能测试：结合实际网络环境调整超时参数，观察响应时间
  - 错误诊断：根据返回信息与日志定位 API Key、URL、网络与提供商差异等问题
- 相关接口
  - POST /api/requirement_analysis/ai-models/{id}/test_connection

**章节来源**
- [apps/requirement_analysis/urls.py:19-30](file://apps/requirement_analysis/urls.py#L19-L30)
- [apps/requirement_analysis/views.py:932-1008](file://apps/requirement_analysis/views.py#L932-L1008)