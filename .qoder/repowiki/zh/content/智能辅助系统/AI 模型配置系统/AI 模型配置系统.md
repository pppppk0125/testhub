# AI 模型配置系统

<cite>
**本文引用的文件**
- [apps/requirement_analysis/models.py](file://apps/requirement_analysis/models.py)
- [apps/requirement_analysis/views.py](file://apps/requirement_analysis/views.py)
- [apps/ui_automation/views_config.py](file://apps/ui_automation/views_config.py)
- [apps/requirement_analysis/ai_models.py](file://apps/requirement_analysis/ai_models.py)
- [apps/requirement_analysis/services.py](file://apps/requirement_analysis/services.py)
- [frontend/src/views/requirement-analysis/AIModelConfig.vue](file://frontend/src/views/requirement-analysis/AIModelConfig.vue)
- [frontend/src/views/configuration/AIIntelligentModeConfig.vue](file://frontend/src/views/configuration/AIIntelligentModeConfig.vue)
- [frontend/src/locales/lang/zh-cn/configuration.js](file://frontend/src/locales/lang/zh-cn/configuration.js)
- [frontend/src/locales/lang/en/configuration.js](file://frontend/src/locales/lang/en/configuration.js)
- [apps/ui_automation/ai_base.py](file://apps/ui_automation/ai_base.py)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构概览](#架构概览)
5. [详细组件分析](#详细组件分析)
6. [依赖分析](#依赖分析)
7. [性能考虑](#性能考虑)
8. [故障排除指南](#故障排除指南)
9. [结论](#结论)
10. [附录](#附录)

## 简介
本技术文档面向 AI 模型配置系统，系统支持多 AI 提供商（OpenAI、Azure OpenAI、Anthropic、Google Gemini、DeepSeek、SiliconFlow、Zhipu 等）的统一接入与管理，提供 AIModelConfig 模型设计、角色配置体系（测试用例编写专家、测试评审专家、Browser Use 文本模式）、提示词配置管理、连接测试、异步调用与流式处理、错误处理与性能优化等能力。文档同时给出最佳实践与故障排除指南，帮助开发者与运维人员高效部署与维护。

## 项目结构
系统由前后端协同组成：
- 后端 Django 应用：
  - requirement_analysis：需求分析与测试用例生成相关模型、服务与视图
  - ui_automation：UI 自动化相关配置与 AI 模式配置
- 前端 Vue 应用：
  - requirement-analysis 页面：AI 模型配置与连接测试
  - configuration 页面：AI 智能模式配置与连接测试
  - 国际化资源：中英文配置文案

```mermaid
graph TB
FE_AIModel["前端: AIModelConfig.vue<br/>需求分析-模型配置"] --> BE_RA_Models["后端: requirement_analysis/models.py<br/>AIModelConfig/PromptConfig/GenerationConfig"]
FE_AIModel --> BE_RA_Views["后端: requirement_analysis/views.py<br/>生成任务与SSE流"]
FE_AIConfig["前端: AIIntelligentModeConfig.vue<br/>智能模式配置"] --> BE_UI_VIEWS["后端: ui_automation/views_config.py<br/>AI智能模式配置与连接测试"]
FE_AIModel --> FE_I18N["前端: 国际化配置"]
FE_AIConfig --> FE_I18N
```

**图表来源**
- [frontend/src/views/requirement-analysis/AIModelConfig.vue:1-120](file://frontend/src/views/requirement-analysis/AIModelConfig.vue#L1-L120)
- [frontend/src/views/configuration/AIIntelligentModeConfig.vue:1-120](file://frontend/src/views/configuration/AIIntelligentModeConfig.vue#L1-L120)
- [apps/requirement_analysis/models.py:199-237](file://apps/requirement_analysis/models.py#L199-L237)
- [apps/requirement_analysis/views.py:2000-2088](file://apps/requirement_analysis/views.py#L2000-L2088)
- [apps/ui_automation/views_config.py:380-530](file://apps/ui_automation/views_config.py#L380-L530)

**章节来源**
- [frontend/src/views/requirement-analysis/AIModelConfig.vue:1-120](file://frontend/src/views/requirement-analysis/AIModelConfig.vue#L1-L120)
- [frontend/src/views/configuration/AIIntelligentModeConfig.vue:1-120](file://frontend/src/views/configuration/AIIntelligentModeConfig.vue#L1-L120)
- [apps/requirement_analysis/models.py:199-237](file://apps/requirement_analysis/models.py#L199-L237)
- [apps/requirement_analysis/views.py:2000-2088](file://apps/requirement_analysis/views.py#L2000-L2088)
- [apps/ui_automation/views_config.py:380-530](file://apps/ui_automation/views_config.py#L380-L530)

## 核心组件
- AIModelConfig 模型：定义模型类型、角色、API Key、基础 URL、模型名、Token 参数、启用状态等字段，支持按角色与模型类型唯一约束与激活控制。
- PromptConfig 模型：管理提示词内容，区分“用例编写提示词”和“用例评审提示词”，支持启用状态与唯一约束。
- GenerationConfig 模型：管理生成行为配置，如默认输出模式（流式/完整）、是否启用自动评审、评审超时等。
- AIModelService：封装 OpenAI 兼容 API 调用、流式调用、续写控制、错误处理与超时配置。
- 视图层：
  - requirement_analysis/views.py：提供生成任务的 SSE 流式输出、任务状态与进度推送。
  - ui_automation/views_config.py：提供 AI 智能模式配置的连接测试接口与默认 Base URL 推断。
- 前端组件：
  - AIModelConfig.vue：需求分析场景的模型配置与连接测试。
  - AIIntelligentModeConfig.vue：UI 自动化场景的智能模式配置与连接测试。
  - 国际化资源：提供中英文文案与提供商映射。

**章节来源**
- [apps/requirement_analysis/models.py:199-237](file://apps/requirement_analysis/models.py#L199-L237)
- [apps/requirement_analysis/models.py:249-279](file://apps/requirement_analysis/models.py#L249-L279)
- [apps/requirement_analysis/models.py:281-325](file://apps/requirement_analysis/models.py#L281-L325)
- [apps/requirement_analysis/models.py:419-800](file://apps/requirement_analysis/models.py#L419-L800)
- [apps/requirement_analysis/views.py:2000-2088](file://apps/requirement_analysis/views.py#L2000-L2088)
- [apps/ui_automation/views_config.py:380-530](file://apps/ui_automation/views_config.py#L380-L530)
- [frontend/src/views/requirement-analysis/AIModelConfig.vue:117-131](file://frontend/src/views/requirement-analysis/AIModelConfig.vue#L117-L131)
- [frontend/src/views/configuration/AIIntelligentModeConfig.vue:92-109](file://frontend/src/views/configuration/AIIntelligentModeConfig.vue#L92-L109)

## 架构概览
系统采用前后端分离架构，前端负责配置与交互，后端负责模型配置、提示词管理、任务调度与流式输出。

```mermaid
graph TB
subgraph "前端"
FE1["AIModelConfig.vue<br/>需求分析配置"]
FE2["AIIntelligentModeConfig.vue<br/>智能模式配置"]
I18N["国际化资源"]
end
subgraph "后端"
RA_Models["requirement_analysis/models.py<br/>AIModelConfig/PromptConfig/GenerationConfig"]
RA_Views["requirement_analysis/views.py<br/>生成任务与SSE"]
UI_Views["ui_automation/views_config.py<br/>智能模式配置与测试"]
RA_Services["requirement_analysis/services.py<br/>文档处理与AI服务占位"]
end
FE1 --> RA_Views
FE2 --> UI_Views
FE1 --> RA_Models
FE2 --> RA_Models
FE1 --> I18N
FE2 --> I18N
```

**图表来源**
- [frontend/src/views/requirement-analysis/AIModelConfig.vue:1-120](file://frontend/src/views/requirement-analysis/AIModelConfig.vue#L1-L120)
- [frontend/src/views/configuration/AIIntelligentModeConfig.vue:1-120](file://frontend/src/views/configuration/AIIntelligentModeConfig.vue#L1-L120)
- [apps/requirement_analysis/models.py:199-237](file://apps/requirement_analysis/models.py#L199-L237)
- [apps/requirement_analysis/views.py:2000-2088](file://apps/requirement_analysis/views.py#L2000-L2088)
- [apps/ui_automation/views_config.py:380-530](file://apps/ui_automation/views_config.py#L380-L530)
- [apps/requirement_analysis/services.py:1-120](file://apps/requirement_analysis/services.py#L1-L120)

## 详细组件分析

### AIModelConfig 模型设计
- 字段说明
  - 名称、模型类型、角色、API Key、基础 URL、模型名、最大 Token、温度、Top P、启用状态、创建者、创建/更新时间
- 角色与模型类型
  - 角色：测试用例编写专家、测试评审专家、Browser Use 文本模式
  - 模型类型：DeepSeek、通义千问、硅基流动、智谱、其他
- 唯一性与激活控制
  - 每个角色在同一模型类型下仅允许一个 is_active=True 的配置（通过应用层控制）
- 用途
  - 作为生成与评审任务的配置载体，绑定 PromptConfig 与生成行为

```mermaid
classDiagram
class AIModelConfig {
+字符串 名称
+枚举 模型类型
+枚举 角色
+字符串 API Key
+URL 基础 URL
+字符串 模型名
+整数 最大Token
+浮点 温度
+浮点 Top P
+布尔 启用状态
+外键 创建者
+时间 创建时间
+时间 更新时间
+get_active_config(model_type, role) AIModelConfig
}
class PromptConfig {
+字符串 名称
+枚举 提示词类型(writer/reviewer)
+文本 内容
+布尔 启用状态
+外键 创建者
+时间 创建/更新
+get_active_config(prompt_type) PromptConfig
}
class GenerationConfig {
+字符串 名称
+枚举 默认输出模式(stream/complete)
+布尔 启用自动评审
+整数 评审超时(秒)
+布尔 启用状态
+时间 创建/更新
+get_active_config() GenerationConfig
}
AIModelConfig --> PromptConfig : "生成/评审任务绑定"
AIModelConfig --> GenerationConfig : "生成行为配置"
```

**图表来源**
- [apps/requirement_analysis/models.py:199-237](file://apps/requirement_analysis/models.py#L199-L237)
- [apps/requirement_analysis/models.py:249-279](file://apps/requirement_analysis/models.py#L249-L279)
- [apps/requirement_analysis/models.py:281-325](file://apps/requirement_analysis/models.py#L281-L325)

**章节来源**
- [apps/requirement_analysis/models.py:199-237](file://apps/requirement_analysis/models.py#L199-L237)
- [apps/requirement_analysis/models.py:249-279](file://apps/requirement_analysis/models.py#L249-L279)
- [apps/requirement_analysis/models.py:281-325](file://apps/requirement_analysis/models.py#L281-L325)

### 提示词配置管理
- 提示词类型
  - 用例编写提示词：指导模型生成高覆盖率、结构化的测试用例
  - 用例评审提示词：指导模型对生成用例进行评审与改进
- 激活策略
  - 每种类型仅允许一个 is_active=True 的提示词
- 使用场景
  - 生成阶段：将提示词作为 system 消息注入
  - 评审阶段：将生成的用例作为 user 消息提交给评审模型

**章节来源**
- [apps/requirement_analysis/models.py:249-279](file://apps/requirement_analysis/models.py#L249-L279)
- [apps/requirement_analysis/models.py:664-740](file://apps/requirement_analysis/models.py#L664-L740)

### 生成行为配置
- 默认输出模式：流式输出或完整输出
- 自动评审：生成完成后自动触发评审与改进
- 评审超时：总时长限制，避免长时间阻塞
- 启用状态：全局生效控制

**章节来源**
- [apps/requirement_analysis/models.py:281-325](file://apps/requirement_analysis/models.py#L281-L325)

### AI 模型服务类（AIModelService）
- OpenAI 兼容 API 调用
  - 自动补全 URL：若未包含 /chat/completions 或 /v1，自动拼接
  - 超时配置：连接/读取/写入/连接池超时均显式设置，支持长文档生成
  - 错误处理：HTTP 状态码、超时、通用异常分类处理
- 流式调用与续写
  - 支持流式返回，按行解析 data: 行
  - 当 finish_reason 为 length 时自动续写，最多续写 5 次
  - 实时回调与缓冲区管理，支持增量保存
- 异步与并发
  - 使用 httpx.AsyncClient 异步调用
  - 生成任务通过 SSE 推送进度与内容增量

```mermaid
sequenceDiagram
participant FE as "前端"
participant VIEW as "后端视图"
participant SVC as "AIModelService"
participant API as "第三方模型API"
FE->>VIEW : "发起生成任务"
VIEW->>SVC : "generate_test_cases_stream(task, callback)"
SVC->>API : "POST /chat/completions (流式)"
API-->>SVC : "SSE数据块"
SVC-->>VIEW : "增量内容/完成信号"
VIEW-->>FE : "SSE推送增量内容"
FE-->>VIEW : "保存中间结果"
VIEW-->>FE : "最终完成"
```

**图表来源**
- [apps/requirement_analysis/models.py:742-800](file://apps/requirement_analysis/models.py#L742-L800)
- [apps/requirement_analysis/views.py:2000-2088](file://apps/requirement_analysis/views.py#L2000-L2088)

**章节来源**
- [apps/requirement_analysis/models.py:419-800](file://apps/requirement_analysis/models.py#L419-L800)
- [apps/requirement_analysis/views.py:2000-2088](file://apps/requirement_analysis/views.py#L2000-L2088)

### 连接测试功能
- UI 自动化智能模式配置测试
  - 支持新增配置时在线测试（提供 provider/model_name/api_key/base_url）
  - 支持已保存配置的连接测试（读取配置并调用 /chat/completions）
  - 默认 Base URL 推断：OpenAI、SiliconFlow、DeepSeek、Anthropic
  - 超时：连接 60 秒，读取 900 秒
- 需求分析模型配置测试
  - 前端发起测试请求，后端调用对应模型的 /chat/completions
  - 成功返回“连接成功”，失败返回错误信息

```mermaid
sequenceDiagram
participant FE as "前端"
participant VIEW as "ui_automation/views_config.py"
participant API as "第三方模型API"
FE->>VIEW : "POST /ui-automation/ai-models/{id}/test_connection/"
VIEW->>API : "POST /chat/completions (带Bearer Token)"
API-->>VIEW : "200/错误"
VIEW-->>FE : "{"message" : "连接成功"}"/错误信息"
```

**图表来源**
- [apps/ui_automation/views_config.py:450-530](file://apps/ui_automation/views_config.py#L450-L530)

**章节来源**
- [apps/ui_automation/views_config.py:380-530](file://apps/ui_automation/views_config.py#L380-L530)
- [frontend/src/views/configuration/AIIntelligentModeConfig.vue:434-459](file://frontend/src/views/configuration/AIIntelligentModeConfig.vue#L434-L459)

### 角色配置系统
- 角色类型
  - 测试用例编写专家：负责生成高质量测试用例
  - 测试评审专家：负责评审与改进用例
  - Browser Use 文本模式：用于 UI 自动化场景的文本模式
- 配置与使用
  - 每个角色绑定一个活跃的 AIModelConfig
  - 生成与评审任务分别使用对应的模型配置与提示词

**章节来源**
- [apps/requirement_analysis/models.py:209-213](file://apps/requirement_analysis/models.py#L209-L213)
- [apps/requirement_analysis/models.py:664-740](file://apps/requirement_analysis/models.py#L664-L740)

### 浏览器自动化增强（Browser Use）
- 适配与修复
  - 修补 Agent.get_model_output，增强 JSON 解析与错误处理
  - 修复 TokenCost 注册 LLM 的响应解析与重试机制
  - 优化截图监控与 CDP 连接超时
  - 工具注册与动作参数规范化，提升稳定性
- 适用场景
  - 与 AI 模型配置联动，实现“文本模式”的浏览器自动化

**章节来源**
- [apps/ui_automation/ai_base.py:200-407](file://apps/ui_automation/ai_base.py#L200-L407)
- [apps/ui_automation/ai_base.py:408-647](file://apps/ui_automation/ai_base.py#L408-L647)
- [apps/ui_automation/ai_base.py:648-769](file://apps/ui_automation/ai_base.py#L648-L769)
- [apps/ui_automation/ai_base.py:770-800](file://apps/ui_automation/ai_base.py#L770-L800)

## 依赖分析
- 组件耦合
  - AIModelConfig 与 PromptConfig/GenerationConfig 通过外键关联，形成配置闭环
  - AIModelService 依赖 httpx 异步客户端与模型 API 协议
  - 前端组件通过 REST API 与后端交互，SSE 用于流式推送
- 外部依赖
  - httpx：异步 HTTP 客户端
  - requests：UI 自动化场景的同步调用
  - Element Plus/Vue i18n：前端交互与国际化

```mermaid
graph LR
FE1["AIModelConfig.vue"] --> RA_Views["requirement_analysis/views.py"]
FE2["AIIntelligentModeConfig.vue"] --> UI_Views["ui_automation/views_config.py"]
RA_Views --> RA_Models["requirement_analysis/models.py"]
UI_Views --> RA_Models
RA_Views --> SVC["AIModelService"]
SVC --> HTTPX["httpx.AsyncClient"]
UI_Views --> REQ["requests"]
```

**图表来源**
- [apps/requirement_analysis/views.py:2000-2088](file://apps/requirement_analysis/views.py#L2000-L2088)
- [apps/ui_automation/views_config.py:380-530](file://apps/ui_automation/views_config.py#L380-L530)
- [apps/requirement_analysis/models.py:419-800](file://apps/requirement_analysis/models.py#L419-L800)

**章节来源**
- [apps/requirement_analysis/views.py:2000-2088](file://apps/requirement_analysis/views.py#L2000-L2088)
- [apps/ui_automation/views_config.py:380-530](file://apps/ui_automation/views_config.py#L380-L530)
- [apps/requirement_analysis/models.py:419-800](file://apps/requirement_analysis/models.py#L419-L800)

## 性能考虑
- 超时与并发
  - 显式设置连接/读取/写入/连接池超时，避免默认超时导致请求失败
  - 使用异步客户端与事件循环，提升并发吞吐
- 流式处理
  - SSE 增量推送，减少前端等待时间
  - 流式缓冲区与位置追踪，支持断点续传与增量保存
- 续写机制
  - 当 finish_reason 为 length 时自动续写，最多 5 次，避免截断
- 资源释放
  - 异步上下文管理器确保连接正确关闭
  - SSE 响应头设置，避免代理层缓存与连接提前断开

[本节为通用性能讨论，无需列出具体文件来源]

## 故障排除指南
- 连接测试失败
  - 检查 API Key 是否正确、Base URL 是否可达、模型名是否匹配
  - 查看后端日志中的状态码与响应体，定位错误原因
  - UI 自动化场景默认 Base URL：OpenAI、SiliconFlow、DeepSeek、Anthropic
- 超时问题
  - 增大超时时间（连接 60 秒，读取 900 秒），确保网络稳定
  - 检查代理与防火墙设置
- 流式输出中断
  - 确认 SSE 响应头设置（Cache-Control、X-Accel-Buffering 等）
  - 生产环境使用 Nginx/Gunicorn，避免本地开发服务器限制
- 续写未生效
  - 确认 finish_reason 为 length 且消息历史正确追加
  - 检查最大 Token 与续写阈值设置
- 权限与唯一性
  - 每个角色同一模型类型仅允许一个活跃配置，切换时需确认禁用其他配置

**章节来源**
- [apps/ui_automation/views_config.py:437-529](file://apps/ui_automation/views_config.py#L437-L529)
- [apps/requirement_analysis/views.py:2070-2088](file://apps/requirement_analysis/views.py#L2070-L2088)
- [apps/requirement_analysis/models.py:582-662](file://apps/requirement_analysis/models.py#L582-L662)

## 结论
本系统通过统一的 AI 模型配置与提示词管理，实现了多提供商、多角色的灵活组合与高效协作。结合异步流式处理与完善的错误处理机制，系统在稳定性与性能方面均有良好表现。建议在生产环境中合理设置超时与缓冲策略，并定期校验连接测试与流式输出的可用性。

[本节为总结性内容，无需列出具体文件来源]

## 附录

### 配置最佳实践
- 提示词模板
  - 用例编写：明确覆盖范围、异常场景与边界条件，要求输出顺序与格式规范
  - 用例评审：强调覆盖率、逻辑性与规范性，输出评分与改进建议
- 参数调优
  - Temperature/Top P：平衡创造性与稳定性；高创造性场景可适当提高
  - Max Tokens：根据文档长度与输出规模调整，避免截断
- 角色与配置
  - 为不同角色配置专用模型与提示词，避免混用
  - 启用自动评审与改进，缩短生成-评审周期

**章节来源**
- [apps/requirement_analysis/models.py:664-740](file://apps/requirement_analysis/models.py#L664-L740)
- [apps/requirement_analysis/models.py:742-800](file://apps/requirement_analysis/models.py#L742-L800)