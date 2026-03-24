# API 接口文档

<cite>
**本文引用的文件**
- [settings.py](file://backend/settings.py)
- [urls.py](file://backend/urls.py)
- [users/urls.py](file://apps/users/urls.py)
- [users/views.py](file://apps/users/views.py)
- [users/serializers.py](file://apps/users/serializers.py)
- [projects/urls.py](file://apps/projects/urls.py)
- [projects/views.py](file://apps/projects/views.py)
- [projects/serializers.py](file://apps/projects/serializers.py)
- [testcases/urls.py](file://apps/testcases/urls.py)
- [testcases/views.py](file://apps/testcases/views.py)
- [testcases/serializers.py](file://apps/testcases/serializers.py)
- [testsuites/urls.py](file://apps/testsuites/urls.py)
- [testsuites/views.py](file://apps/testsuites/views.py)
- [api_testing/urls.py](file://apps/api_testing/urls.py)
- [api_testing/views.py](file://apps/api_testing/views.py)
- [api_testing/serializers.py](file://apps/api_testing/serializers.py)
- [data_factory/urls.py](file://apps/data_factory/urls.py)
- [data_factory/views.py](file://apps/data_factory/views.py)
- [data_factory/serializers.py](file://apps/data_factory/serializers.py)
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
本文件为 TestHub 平台的 API 接口文档，覆盖用户管理、项目管理、测试管理、接口测试、数据工厂等模块的 RESTful 接口设计与实现规范。内容包括：
- 请求/响应格式、参数、状态码
- 认证与授权机制（JWT、Token、Session）
- 错误处理策略与错误码约定
- 接口调用示例（curl、JavaScript、Python）
- API 版本管理与向后兼容建议
- API 测试指南与调试技巧

## 项目结构
后端基于 Django + Django REST Framework 构建，采用模块化应用划分，统一通过根路由聚合。主要模块与路由前缀如下：
- 用户认证：/api/auth/, /api/users/
- 项目管理：/api/projects/
- 测试用例：/api/testcases/
- 测试套件：/api/testsuites/
- 接口测试：/api/（api-testing 子模块）
- 数据工厂：/api/data-factory/

```mermaid
graph TB
Root["根路由<br/>backend/urls.py"] --> Auth["用户认证<br/>/api/auth/, /api/users/"]
Root --> Projects["项目管理<br/>/api/projects/"]
Root --> TestCases["测试用例<br/>/api/testcases/"]
Root --> TestSuites["测试套件<br/>/api/testsuites/"]
Root --> ApiTesting["接口测试<br/>/api/"]
Root --> DataFactory["数据工厂<br/>/api/data-factory/"]
Auth --> UsersUrls["apps/users/urls.py"]
Projects --> ProjUrls["apps/projects/urls.py"]
TestCases --> TcUrls["apps/testcases/urls.py"]
TestSuites --> TsUrls["apps/testsuites/urls.py"]
ApiTesting --> AtUrls["apps/api_testing/urls.py"]
DataFactory --> DfUrls["apps/data_factory/urls.py"]
```

图表来源
- [urls.py:13-35](file://backend/urls.py#L13-L35)
- [users/urls.py:5-15](file://apps/users/urls.py#L5-L15)
- [projects/urls.py:4-13](file://apps/projects/urls.py#L4-L13)
- [testcases/urls.py:1-20](file://apps/testcases/urls.py#L1-L20)
- [testsuites/urls.py:1-4](file://apps/testsuites/urls.py#L1-L4)
- [api_testing/urls.py:32-34](file://apps/api_testing/urls.py#L32-L34)
- [data_factory/urls.py:8-11](file://apps/data_factory/urls.py#L8-L11)

章节来源
- [urls.py:13-35](file://backend/urls.py#L13-L35)

## 核心组件
- 认证与授权
  - 默认启用 JWT（优先）、Token、Session 三种认证方式；默认权限为“已登录用户”。
  - JWT 配置：access 过期 60 分钟，refresh 7 天；支持刷新轮换与黑名单。
- 跨域与安全
  - CORS 支持多源，开发默认允许本地地址；生产环境可通过环境变量配置。
  - CSRF 在开发环境可放宽，生产环境严格校验。
- 文档与 Schema
  - 使用 drf-spectacular 提供 OpenAPI/Swagger/ReDoc 文档。

章节来源
- [settings.py:148-204](file://backend/settings.py#L148-L204)
- [settings.py:217-269](file://backend/settings.py#L217-L269)
- [settings.py:276-282](file://backend/settings.py#L276-L282)

## 架构总览
```mermaid
graph TB
Client["客户端"] --> DRF["DRF 视图/视图集"]
DRF --> Ser["序列化器"]
DRF --> Perm["权限类<br/>IsAuthenticated"]
DRF --> Filter["过滤/搜索/排序"]
DRF --> Pag["分页"]
DRF --> Model["模型"]
Model --> DB["数据库"]
```

图表来源
- [settings.py:148-169](file://backend/settings.py#L148-L169)
- [api_testing/views.py:65-113](file://apps/api_testing/views.py#L65-L113)
- [data_factory/views.py:44-76](file://apps/data_factory/views.py#L44-L76)

## 详细组件分析

### 用户管理模块（/api/auth/, /api/users/）
- 认证流程
  - 注册：创建用户并返回 token（兼容 Token 与临时标识）。
  - 登录：返回 JWT access/refresh 及用户信息。
  - 刷新：使用 refresh token 获取新的 access token。
  - 退出：尝试将 refresh token 加入黑名单，并清理旧 token。
- 关键接口
  - GET /api/users/me/：获取当前用户信息
  - POST /api/auth/register/：注册
  - POST /api/auth/login/：登录
  - POST /api/auth/logout/：登出
  - GET /api/users/users/：用户列表
  - GET/PUT/DELETE /api/users/users/{id}/：用户详情

```mermaid
sequenceDiagram
participant C as "客户端"
participant U as "用户视图<br/>users/views.py"
participant JWT as "JWT 令牌"
participant Token as "Token 兼容"
C->>U : POST /api/auth/login/
U->>U : 校验凭据
U->>JWT : 生成 refresh/access
U-->>C : 返回 {user, access, refresh}
C->>U : POST /api/auth/logout/
U->>JWT : 将 refresh 加入黑名单
U->>Token : 删除旧 Token
U-->>C : 返回 {message}
```

图表来源
- [users/views.py:54-102](file://apps/users/views.py#L54-L102)
- [users/urls.py:5-15](file://apps/users/urls.py#L5-L15)

章节来源
- [users/urls.py:5-15](file://apps/users/urls.py#L5-L15)
- [users/views.py:14-120](file://apps/users/views.py#L14-L120)
- [users/serializers.py:18-60](file://apps/users/serializers.py#L18-L60)

### 项目管理模块（/api/projects/）
- 功能点
  - 项目列表/创建：支持过滤、搜索、排序；创建时自动设为拥有者。
  - 成员管理：仅拥有者可添加/移除成员；支持查询成员列表。
  - 环境变量：按项目列出环境变量。
- 关键接口
  - GET/POST /api/projects/：项目列表与创建
  - GET /api/projects/all/：获取所有项目（简要字段）
  - GET/PUT/DELETE /api/projects/{id}/：项目详情
  - GET /api/projects/{id}/members/：成员列表
  - POST /api/projects/{id}/members/add/：添加成员
  - DELETE /api/projects/{id}/members/{member_id}/：移除成员
  - GET/POST /api/projects/{id}/environments/：环境列表

```mermaid
flowchart TD
Start(["进入项目管理"]) --> List["GET /api/projects/ 列表"]
List --> Create{"POST /api/projects/ 创建？"}
Create --> |是| OwnerCheck["校验拥有者权限"]
OwnerCheck --> AddMember["POST /api/projects/{id}/members/add/ 添加成员"]
AddMember --> RemoveMember["DELETE /api/projects/{id}/members/{member_id}/ 移除成员"]
Create --> |否| Detail["GET/PUT/DELETE /api/projects/{id}/ 详情"]
Detail --> EnvList["GET/POST /api/projects/{id}/environments/ 环境列表"]
RemoveMember --> EnvList
```

图表来源
- [projects/urls.py:4-13](file://apps/projects/urls.py#L4-L13)
- [projects/views.py:10-123](file://apps/projects/views.py#L10-L123)

章节来源
- [projects/urls.py:4-13](file://apps/projects/urls.py#L4-L13)
- [projects/views.py:10-123](file://apps/projects/views.py#L10-L123)
- [projects/serializers.py:23-41](file://apps/projects/serializers.py#L23-L41)

### 测试用例模块（/api/testcases/）
- 功能点
  - 测试用例列表：支持按优先级、类型、项目过滤，搜索标题/描述，按创建/更新时间排序。
  - 详情：支持检索作者、负责人、项目、版本、步骤、附件、评论等。
  - 创建/更新：自动绑定作者与项目；支持版本关联。
- 关键接口
  - GET/POST /api/testcases/：列表与创建
  - GET/PUT/DELETE /api/testcases/{id}/：详情

章节来源
- [testcases/urls.py:1-20](file://apps/testcases/urls.py#L1-L20)
- [testcases/views.py:18-130](file://apps/testcases/views.py#L18-L130)
- [testcases/serializers.py:29-128](file://apps/testcases/serializers.py#L29-L128)

### 测试套件模块（/api/testsuites/）
- 当前实现
  - 该模块暂无具体视图实现，仅保留路由占位。

章节来源
- [testsuites/urls.py:1-4](file://apps/testsuites/urls.py#L1-L4)
- [testsuites/views.py:1-4](file://apps/testsuites/views.py#L1-L4)

### 接口测试模块（/api/）
- 路由与视图集
  - 通过 DefaultRouter 注册多个视图集，覆盖项目、集合、请求、环境、历史、套件、执行、定时任务、通知、操作日志、AI 配置等。
- 示例接口（节选）
  - 项目：GET/POST /api-testing/projects/；GET/PUT/DELETE /api-testing/projects/{id}/
  - 集合：GET/POST /api-testing/collections/；GET/PUT/DELETE /api-testing/collections/{id}/
  - 请求：GET/POST /api-testing/requests/；GET/PUT/DELETE /api-testing/requests/{id}/
  - 环境：GET/POST /api-testing/environments/；GET/PUT/DELETE /api-testing/environments/{id}/
  - 历史：GET/POST /api-testing/histories/；GET /api-testing/histories/{id}/
  - 套件：GET/POST /api-testing/test-suites/；GET/PUT/DELETE /api-testing/test-suites/{id}/
  - 执行：GET/POST /api-testing/test-executions/；GET /api-testing/test-executions/{id}/
  - 定时任务：GET/POST /api-testing/scheduled-tasks/；GET/PUT/DELETE /api-testing/scheduled-tasks/{id}/
  - 通知：GET/POST /api-testing/notification-logs/；GET/POST /api-testing/task-notification-settings/
  - 日志：GET /api-testing/operation-logs/
  - AI 配置：GET/POST /api-testing/ai-service-configs/；GET/PUT/DELETE /api-testing/ai-service-configs/{id}/
  - 仪表盘：GET /api-testing/dashboard/
  - 示例项目：POST /api-testing/projects/create-sample

```mermaid
classDiagram
class ApiProjectViewSet
class ApiCollectionViewSet
class ApiRequestViewSet
class EnvironmentViewSet
class RequestHistoryViewSet
class TestSuiteViewSet
class TestSuiteRequestViewSet
class TestExecutionViewSet
class ScheduledTaskViewSet
class NotificationLogViewSet
class TaskNotificationSettingViewSet
class OperationLogViewSet
class AIServiceConfigViewSet
class ApiDashboardViewSet
ApiProjectViewSet <.. ApiCollectionViewSet : "一对多"
ApiCollectionViewSet <.. ApiRequestViewSet : "一对多"
ApiProjectViewSet <.. EnvironmentViewSet : "一对多"
ApiRequestViewSet <.. RequestHistoryViewSet : "一对多"
TestSuiteViewSet <.. TestSuiteRequestViewSet : "一对多"
TestSuiteViewSet <.. TestExecutionViewSet : "一对多"
ScheduledTaskViewSet <.. TaskExecutionLogViewSet : "一对多"
TestExecutionViewSet <.. NotificationLogViewSet : "一对多"
AIServiceConfigViewSet ..> ApiProjectViewSet : "配置关联"
```

图表来源
- [api_testing/urls.py:14-31](file://apps/api_testing/urls.py#L14-L31)
- [api_testing/views.py:65-135](file://apps/api_testing/views.py#L65-L135)

章节来源
- [api_testing/urls.py:14-34](file://apps/api_testing/urls.py#L14-L34)
- [api_testing/views.py:65-200](file://apps/api_testing/views.py#L65-L200)
- [api_testing/serializers.py:31-200](file://apps/api_testing/serializers.py#L31-L200)

### 数据工厂模块（/api/data-factory/）
- 功能点
  - 执行工具并生成数据，支持保存到记录、标签过滤、分类查询、缓存与分页。
  - 提供工具类别与工具清单查询能力。
- 关键接口
  - GET/POST /api/data-factory/：列表与执行
  - GET/POST /api/data-factory/tools/categories/：工具分类
  - GET /api/data-factory/tools/list/：工具清单
  - DELETE /api/data-factory/{id}/：删除记录

```mermaid
flowchart TD
DFStart["POST /api/data-factory/ 执行工具"] --> Validate["校验输入参数"]
Validate --> Exec["执行工具并生成输出"]
Exec --> Save{"是否保存？"}
Save --> |是| CreateRec["创建记录并返回记录ID"]
Save --> |否| ReturnOnly["直接返回输出"]
CreateRec --> ClearCache["清除用户相关缓存"]
ReturnOnly --> Done["返回结果"]
ClearCache --> Done
```

图表来源
- [data_factory/urls.py:8-11](file://apps/data_factory/urls.py#L8-L11)
- [data_factory/views.py:119-157](file://apps/data_factory/views.py#L119-L157)

章节来源
- [data_factory/urls.py:8-11](file://apps/data_factory/urls.py#L8-L11)
- [data_factory/views.py:44-200](file://apps/data_factory/views.py#L44-L200)
- [data_factory/serializers.py:35-43](file://apps/data_factory/serializers.py#L35-L43)

## 依赖分析
- 认证链路
  - DRF 默认认证类包含 JWT、Token、Session；JWT 优先。
  - 用户视图在登录时优先返回 JWT，并兼容旧 Token。
- 权限链路
  - 大多数视图集/视图要求 IsAuthenticated；部分项目成员管理接口对拥有者进行额外校验。
- 过滤/搜索/排序/分页
  - 统一使用 DjangoFilterBackend、SearchFilter、OrderingFilter 与 PageNumberPagination。

```mermaid
graph LR
DRF["DRF 配置<br/>settings.py"] --> Auth["JWT/Token/Session"]
DRF --> Perm["IsAuthenticated"]
DRF --> Filter["过滤/搜索/排序"]
DRF --> Pag["分页"]
Auth --> Views["各模块视图"]
Perm --> Views
Filter --> Views
Pag --> Views
```

图表来源
- [settings.py:148-169](file://backend/settings.py#L148-L169)
- [users/views.py:54-73](file://apps/users/views.py#L54-L73)
- [projects/views.py:44-56](file://apps/projects/views.py#L44-L56)

章节来源
- [settings.py:148-169](file://backend/settings.py#L148-L169)
- [projects/views.py:44-56](file://apps/projects/views.py#L44-L56)

## 性能考虑
- 分页与缓存
  - 默认分页大小 20，最大 1000；数据工厂对历史列表进行缓存（3 分钟），并支持按用户维度清理缓存。
- 查询优化
  - 项目/用例等视图使用 select_related/prefetch_related 减少 N+1 查询。
- 并发与异步
  - 数据工厂视图使用同步转异步辅助（sync_to_async）以适配异步场景，但核心仍为同步视图。

章节来源
- [settings.py:158-159](file://backend/settings.py#L158-L159)
- [data_factory/views.py:77-117](file://apps/data_factory/views.py#L77-L117)
- [testcases/views.py:33-44](file://apps/testcases/views.py#L33-L44)

## 故障排查指南
- 常见错误与处理
  - 未登录/权限不足：返回 401/403，检查 Authorization 头与 JWT 有效性。
  - 参数校验失败：返回 400，检查请求体 JSON 结构与必填字段。
  - 资源不存在：返回 404，确认资源 ID 与所属关系。
  - 服务内部错误：返回 500，查看后端日志定位异常。
- 调试建议
  - 使用 Swagger/ReDoc 查看接口定义与示例。
  - 在开发环境开启详细日志，关注 apps.* 模块日志。
  - 使用 curl 或 Postman 逐步验证请求头、Body 与响应。
- CORS 与 CSRF
  - 若跨域失败，检查 CORS_ALLOWED_ORIGINS 与 CORS_ALLOW_HEADERS 配置。
  - 生产环境务必启用 CSRF 校验与安全 Cookie 设置。

章节来源
- [settings.py:217-269](file://backend/settings.py#L217-L269)
- [settings.py:326-391](file://backend/settings.py#L326-L391)

## 结论
本平台 API 采用标准的 RESTful 设计，结合 JWT 与 Token 的双轨认证，配合过滤/搜索/排序/分页等通用能力，覆盖用户、项目、测试、接口测试与数据工厂等核心业务。建议在生产环境中严格启用 CSRF、CORS 与安全头配置，并通过文档与测试保障接口稳定性与可维护性。

## 附录

### 认证与授权机制
- 认证方式
  - JWT：Authorization: Bearer <access_token>
  - Token：Authorization: Token <token>
  - Session：Cookie（浏览器场景）
- 权限策略
  - 默认 IsAuthenticated；部分资源（如项目成员管理）对拥有者进行额外校验。
- 刷新与登出
  - 使用 /api/auth/token/refresh/ 刷新 access token。
  - 登出时提交 refresh token 至 /api/auth/logout/ 以加入黑名单。

章节来源
- [settings.py:148-204](file://backend/settings.py#L148-L204)
- [users/urls.py:14-15](file://apps/users/urls.py#L14-L15)
- [users/views.py:54-102](file://apps/users/views.py#L54-L102)

### 错误处理与状态码
- 通用状态码
  - 200 OK、201 Created、204 No Content、400 Bad Request、401 Unauthorized、403 Forbidden、404 Not Found、500 Internal Server Error
- 错误响应格式
  - 字典结构，常见字段：error、message、detail 等，便于前端统一处理。
- 异常捕获
  - 视图层对异常进行捕获并返回标准化错误响应。

章节来源
- [data_factory/views.py:115-117](file://apps/data_factory/views.py#L115-L117)
- [users/views.py:77-102](file://apps/users/views.py#L77-L102)

### 接口调用示例（说明）
- curl
  - 登录获取 JWT：curl -X POST http(s)://host/api/auth/login/ -H "Content-Type: application/json" -d '{"username":"...","password":"..."}'
  - 带 JWT 访问受保护接口：curl -H "Authorization: Bearer <access_token>" http(s)://host/api/projects/
- JavaScript（Fetch）
  - 发起带认证的请求，设置 headers: { "Authorization": "Bearer <access_token>" }，处理响应 JSON。
- Python（requests）
  - session.headers.update({"Authorization": "Bearer <access_token>"})，然后调用 .get/.post 等方法。

### API 文档与测试
- 在线文档
  - Swagger: /api/docs/
  - ReDoc: /api/redoc/
  - Schema: /api/schema/
- 测试建议
  - 使用 Swagger/Postman 导出 OpenAPI YAML，再用工具生成测试脚本。
  - 针对鉴权、权限边界、并发与异常场景编写回归用例。
  - 使用断言库校验响应状态码、字段与数据结构。

章节来源
- [urls.py:15-17](file://backend/urls.py#L15-L17)
- [settings.py:276-282](file://backend/settings.py#L276-L282)

### 版本管理与迁移
- 版本号
  - 当前 OpenAPI 版本为 1.0.0。
- 向后兼容
  - 新增字段建议可选并保持默认值；避免删除或重命名现有字段。
- 迁移指南
  - 字段变更需提供迁移脚本；接口变更应先在新版本中提供兼容接口，再逐步淘汰旧接口。
  - 重大变更前发布预发布版本并提供迁移说明。

章节来源
- [settings.py:277-282](file://backend/settings.py#L277-L282)