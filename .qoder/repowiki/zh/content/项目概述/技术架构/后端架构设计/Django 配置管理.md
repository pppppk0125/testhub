# Django 配置管理

<cite>
**本文引用的文件**
- [settings.py](file://backend/settings.py)
- [manage.py](file://manage.py)
- [asgi.py](file://backend/asgi.py)
- [wsgi.py](file://backend/wsgi.py)
- [middleware.py](file://backend/middleware.py)
- [PROD_DEPLOY_LINUX.md](file://docs/APP/PROD_DEPLOY_LINUX.md)
- [requirements.txt](file://requirements.txt)
- [key.py](file://docs/key.py)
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
本文件面向 TestHub 平台的 Django 配置管理，系统性梳理 settings.py 中的关键配置项与最佳实践，涵盖应用安装、数据库、国际化、静态/媒体文件、环境变量、CSRF/CORS、JWT、Celery/Channels/Redis、日志与运维部署等主题。文档同时给出开发与生产环境的差异化策略，并提供可视化图表帮助理解配置关系与运行流程。

## 项目结构
后端配置位于 backend/settings.py，入口脚本通过 manage.py 与 WSGI/ASGI 启动器加载该配置；生产部署参考 docs/APP/PROD_DEPLOY_LINUX.md，明确 .env 环境变量、systemd 服务与 Nginx 反向代理配置。

```mermaid
graph TB
A["manage.py<br/>设置 DJANGO_SETTINGS_MODULE"] --> B["settings.py<br/>Django 配置总入口"]
A --> C["wsgi.py<br/>WSGI 应用入口"]
A --> D["asgi.py<br/>ASGI 应用入口"]
D --> E["channels<br/>WebSocket 支持"]
B --> F["INSTALLED_APPS<br/>应用注册"]
B --> G["DATABASES<br/>MySQL 连接"]
B --> H["REST_FRAMEWORK/JWT<br/>认证与分页"]
B --> I["CORS/CSRF<br/>跨域与安全"]
B --> J["静态/媒体/日志<br/>文件与日志配置"]
B --> K["Celery/Redis<br/>异步任务"]
```

**图表来源**
- [manage.py:9-9](file://manage.py#L9-L9)
- [settings.py:59-59](file://backend/settings.py#L59-L59)
- [settings.py:94-107](file://backend/settings.py#L94-L107)
- [settings.py:149-169](file://backend/settings.py#L149-L169)
- [settings.py:217-268](file://backend/settings.py#L217-L268)
- [asgi.py:17-31](file://backend/asgi.py#L17-L31)
- [wsgi.py:9-11](file://backend/wsgi.py#L9-L11)

**章节来源**
- [manage.py:9-9](file://manage.py#L9-L9)
- [settings.py:59-59](file://backend/settings.py#L59-L59)
- [settings.py:94-107](file://backend/settings.py#L94-L107)
- [settings.py:149-169](file://backend/settings.py#L149-L169)
- [settings.py:217-268](file://backend/settings.py#L217-L268)
- [asgi.py:17-31](file://backend/asgi.py#L17-L31)
- [wsgi.py:9-11](file://backend/wsgi.py#L9-L11)

## 核心组件
- 应用安装配置（DJANGO_APPS、THIRD_PARTY_APPS、LOCAL_APPS）
  - DJANGO_APPS：Django 核心应用
  - THIRD_PARTY_APPS：DRF、JWT、CORS、过滤器、文档、Channels 等
  - LOCAL_APPS：平台业务应用（用户、项目、用例、执行、报告、评审、版本、助手、需求分析、接口/UI/APP 自动化、核心、数据工厂）
- 数据库配置（MySQL）
  - ENGINE：mysql
  - NAME/USER/PASSWORD/HOST/PORT：通过环境变量注入
  - charset：utf8mb4
  - init_command：严格事务模式
- 国际化配置
  - LANGUAGE_CODE：默认简体中文
  - TIME_ZONE：默认 Asia/Shanghai
  - USE_I18N/USE_TZ：开启国际化与时区
- 静态文件与媒体文件
  - STATIC_URL/STATIC_ROOT：收集至 static_files
  - MEDIA_URL/MEDIA_ROOT：媒体资源根目录
- 认证与权限
  - AUTH_USER_MODEL：自定义用户模型
  - DEFAULT_AUTHENTICATION_CLASSES：JWT 优先，Token 与 Session 兼容
  - DEFAULT_PERMISSION_CLASSES：IsAuthenticated
  - DEFAULT_PAGINATION_CLASS：PageNumber 分页
  - DEFAULT_FILTER_BACKENDS：过滤、搜索、排序
  - DEFAULT_SCHEMA_CLASS：drf-spectacular
- JWT 配置
  - ACCESS/REFRESH 生命周期、轮换与黑名单
  - 签名算法与头部类型
- CSRF/CORS
  - 开发：宽松策略，允许本地前端端口，支持 SSE 头部
  - 生产：可由环境变量精确控制允许来源，或允许全部来源
- 缓存、邮件、日志、Channels/Celery/Redis
  - 本地内存缓存、自定义邮件后端、多处理器日志、Redis 作为 Broker/结果后端、Redis Channel Layer

**章节来源**
- [settings.py:20-57](file://backend/settings.py#L20-L57)
- [settings.py:94-107](file://backend/settings.py#L94-L107)
- [settings.py:124-131](file://backend/settings.py#L124-L131)
- [settings.py:133-141](file://backend/settings.py#L133-L141)
- [settings.py:145-169](file://backend/settings.py#L145-L169)
- [settings.py:171-204](file://backend/settings.py#L171-L204)
- [settings.py:206-268](file://backend/settings.py#L206-L268)
- [settings.py:284-306](file://backend/settings.py#L284-L306)
- [settings.py:308-320](file://backend/settings.py#L308-L320)
- [settings.py:325-391](file://backend/settings.py#L325-L391)
- [settings.py:289-297](file://backend/settings.py#L289-L297)

## 架构总览
下图展示 Django 在不同运行模式下的启动链路与配置加载关系。

```mermaid
sequenceDiagram
participant CLI as "命令行"
participant Manage as "manage.py"
participant Env as "环境变量(.env)"
participant WSGI as "WSGI 应用"
participant ASGI as "ASGI 应用"
participant Settings as "settings.py"
CLI->>Manage : 执行命令
Manage->>Env : 读取 DJANGO_SETTINGS_MODULE
Manage->>Settings : 导入配置
alt WSGI 模式
Manage->>WSGI : get_wsgi_application()
WSGI-->>CLI : HTTP 服务
else ASGI 模式
Manage->>ASGI : get_asgi_application()
ASGI-->>CLI : HTTP/WebSocket 服务
end
```

**图表来源**
- [manage.py:9-9](file://manage.py#L9-L9)
- [wsgi.py:9-11](file://backend/wsgi.py#L9-L11)
- [asgi.py:11-13](file://backend/asgi.py#L11-L13)
- [settings.py:9-18](file://backend/settings.py#L9-L18)

**章节来源**
- [manage.py:9-9](file://manage.py#L9-L9)
- [wsgi.py:9-11](file://backend/wsgi.py#L9-L11)
- [asgi.py:11-13](file://backend/asgi.py#L11-L13)
- [settings.py:9-18](file://backend/settings.py#L9-L18)

## 详细组件分析

### 应用安装配置（INSTALLED_APPS）
- 分类清晰：框架核心、第三方、本地业务
- 本地应用采用显式配置，便于按需启用/禁用
- Channels 用于 WebSocket 支持

```mermaid
graph LR
A["DJANGO_APPS"] --> C["INSTALLED_APPS"]
B["THIRD_PARTY_APPS"] --> C
D["LOCAL_APPS"] --> C
```

**图表来源**
- [settings.py:20-57](file://backend/settings.py#L20-L57)
- [settings.py:59-59](file://backend/settings.py#L59-L59)

**章节来源**
- [settings.py:20-57](file://backend/settings.py#L20-L57)
- [settings.py:59-59](file://backend/settings.py#L59-L59)

### 数据库配置（MySQL）
- 使用 PyMySQL 作为驱动
- 字符集 utf8mb4，严格事务模式
- 通过环境变量注入凭据与主机信息

```mermaid
flowchart TD
Start(["读取 DATABASES"]) --> Engine["选择 MySQL 引擎"]
Engine --> Params["读取 DB_* 环境变量"]
Params --> Charset["设置字符集 utf8mb4"]
Charset --> Strict["设置 STRICT_TRANS_TABLES"]
Strict --> Done(["连接建立"])
```

**图表来源**
- [settings.py:94-107](file://backend/settings.py#L94-L107)
- [requirements.txt:109-109](file://requirements.txt#L109-L109)

**章节来源**
- [settings.py:94-107](file://backend/settings.py#L94-L107)
- [requirements.txt:109-109](file://requirements.txt#L109-L109)

### 国际化与静态/媒体文件
- 语言与时区通过环境变量可控
- 静态文件统一收集至 static_files，媒体文件指向 media 目录

```mermaid
flowchart TD
L["LANGUAGE_CODE/TIME_ZONE"] --> I18N["国际化开关"]
U["USE_I18N/USE_TZ"] --> I18N
S["STATIC_URL/STATIC_ROOT"] --> Collect["collectstatic 收集"]
M["MEDIA_URL/MEDIA_ROOT"] --> Serve["静态/媒体服务"]
```

**图表来源**
- [settings.py:124-131](file://backend/settings.py#L124-L131)
- [settings.py:133-141](file://backend/settings.py#L133-L141)

**章节来源**
- [settings.py:124-131](file://backend/settings.py#L124-L131)
- [settings.py:133-141](file://backend/settings.py#L133-L141)

### 认证、权限与分页
- 认证：JWT 优先，兼容 Token 与 Session
- 权限：默认要求认证
- 分页：页码分页，每页固定条数
- 过滤：django-filter、搜索、排序
- 文档：drf-spectacular

```mermaid
classDiagram
class DRF {
+DEFAULT_AUTHENTICATION_CLASSES
+DEFAULT_PERMISSION_CLASSES
+DEFAULT_PAGINATION_CLASS
+DEFAULT_FILTER_BACKENDS
+DEFAULT_SCHEMA_CLASS
}
class JWT {
+ACCESS_TOKEN_LIFETIME
+REFRESH_TOKEN_LIFETIME
+BLACKLIST_AFTER_ROTATION
+ALGORITHM
}
DRF --> JWT : "使用"
```

**图表来源**
- [settings.py:149-169](file://backend/settings.py#L149-L169)
- [settings.py:171-204](file://backend/settings.py#L171-L204)

**章节来源**
- [settings.py:149-169](file://backend/settings.py#L149-L169)
- [settings.py:171-204](file://backend/settings.py#L171-L204)

### CSRF 与 CORS
- 开发环境：宽松策略，允许本地前端端口，支持 SSE 头部
- 生产环境：可通过环境变量精确控制允许来源，或允许全部来源
- CSRF Cookie 安全策略随 DEBUG 动态调整

```mermaid
flowchart TD
Dev{"DEBUG ?"} --> |是| AllowLocal["允许本地前端端口<br/>支持SSE头部"]
Dev --> |否| EnvCfg{"配置了 CORS_ALLOWED_ORIGINS ?"}
EnvCfg --> |是| UseEnv["使用环境变量来源"]
EnvCfg --> |否| AllowAll["允许所有来源"]
AllowLocal --> CSRF["CSRF Cookie 策略宽松"]
UseEnv --> CSRF
AllowAll --> CSRF
```

**图表来源**
- [settings.py:217-268](file://backend/settings.py#L217-L268)
- [settings.py:206-216](file://backend/settings.py#L206-L216)

**章节来源**
- [settings.py:217-268](file://backend/settings.py#L217-L268)
- [settings.py:206-216](file://backend/settings.py#L206-L216)

### 日志、缓存、邮件与 Channels/Celery/Redis
- 日志：多处理器（文件/控制台），按模块细分
- 缓存：本地内存缓存
- 邮件：自定义后端，支持 TLS/SSL
- Channels：基于 Redis 的 Channel Layer
- Celery：Redis 作为 Broker 与结果后端

```mermaid
graph TB
Log["日志配置"] --> Handlers["文件/控制台处理器"]
Cache["缓存配置"] --> Mem["LocMemCache"]
Mail["邮件配置"] --> Backend["自定义后端"]
Chan["Channels"] --> RedisCL["Redis Channel Layer"]
Celery["Celery"] --> RedisBroker["Redis Broker/Backend"]
```

**图表来源**
- [settings.py:325-391](file://backend/settings.py#L325-L391)
- [settings.py:299-306](file://backend/settings.py#L299-L306)
- [settings.py:308-320](file://backend/settings.py#L308-L320)
- [settings.py:289-297](file://backend/settings.py#L289-L297)
- [settings.py:284-288](file://backend/settings.py#L284-L288)

**章节来源**
- [settings.py:325-391](file://backend/settings.py#L325-L391)
- [settings.py:299-306](file://backend/settings.py#L299-L306)
- [settings.py:308-320](file://backend/settings.py#L308-L320)
- [settings.py:289-297](file://backend/settings.py#L289-L297)
- [settings.py:284-288](file://backend/settings.py#L284-L288)

### 环境变量与安全配置
- SECRET_KEY：必须在生产环境设置，开发默认值仅用于本地
- DEBUG：开发默认 True，生产应设为 False
- ALLOWED_HOSTS：开发允许通配符，生产必须明确白名单
- CSRF Cookie：生产环境启用安全标志与 SameSite Strict
- CORS_ALLOWED_ORIGINS：可通过环境变量注入，生产建议精确控制

```mermaid
flowchart TD
Env["环境变量"] --> SK["SECRET_KEY"]
Env --> DBG["DEBUG"]
Env --> AH["ALLOWED_HOSTS"]
Env --> CORS["CORS_ALLOWED_ORIGINS"]
SK --> Sec["安全密钥"]
DBG --> Mode{"开发/生产模式"}
AH --> Hosts["主机白名单"]
CORS --> Origins["允许来源"]
Mode --> |生产| Strict["CSRF Cookie 严格模式"]
Mode --> |开发| Lax["CSRF Cookie 宽松模式"]
```

**图表来源**
- [settings.py:9-18](file://backend/settings.py#L9-L18)
- [settings.py:206-216](file://backend/settings.py#L206-L216)
- [settings.py:217-268](file://backend/settings.py#L217-L268)
- [PROD_DEPLOY_LINUX.md:52-64](file://docs/APP/PROD_DEPLOY_LINUX.md#L52-L64)

**章节来源**
- [settings.py:9-18](file://backend/settings.py#L9-L18)
- [settings.py:206-216](file://backend/settings.py#L206-L216)
- [settings.py:217-268](file://backend/settings.py#L217-L268)
- [PROD_DEPLOY_LINUX.md:52-64](file://docs/APP/PROD_DEPLOY_LINUX.md#L52-L64)

### CSRF 中间件与禁用策略
- 自定义中间件对 /api/ 路径禁用 CSRF 校验，配合 JWT 认证
- 生产环境建议通过 CORS/CSRF Cookie 策略实现更细粒度控制

```mermaid
sequenceDiagram
participant Client as "客户端"
participant MW as "DisableCSRFMiddleware"
participant View as "视图函数"
Client->>MW : 请求 /api/*
MW->>MW : 标记禁用 CSRF
MW->>View : 继续处理
View-->>Client : 响应
```

**图表来源**
- [middleware.py:3-7](file://backend/middleware.py#L3-L7)

**章节来源**
- [middleware.py:3-7](file://backend/middleware.py#L3-L7)

## 依赖分析
- 运行时依赖：Django、DRF、JWT、CORS、Channels、Redis、PyMySQL
- 部署依赖：systemd、Nginx、daphne（ASGI 服务器）

```mermaid
graph TB
Django["Django"] --> DRF["DRF"]
Django --> JWT["djangorestframework-simplejwt"]
Django --> CORS["django-cors-headers"]
Django --> Channels["channels + channels-redis"]
Django --> MySQL["PyMySQL"]
Django --> Redis["redis"]
Nginx["Nginx"] --> ASGI["Daphne/ASGI"]
```

**图表来源**
- [requirements.txt:35-43](file://requirements.txt#L35-L43)
- [requirements.txt:109-109](file://requirements.txt#L109-L109)
- [requirements.txt:190-192](file://requirements.txt#L190-L192)
- [PROD_DEPLOY_LINUX.md:43-43](file://docs/APP/PROD_DEPLOY_LINUX.md#L43-L43)

**章节来源**
- [requirements.txt:35-43](file://requirements.txt#L35-L43)
- [requirements.txt:109-109](file://requirements.txt#L109-L109)
- [requirements.txt:190-192](file://requirements.txt#L190-L192)
- [PROD_DEPLOY_LINUX.md:43-43](file://docs/APP/PROD_DEPLOY_LINUX.md#L43-L43)

## 性能考虑
- 数据库层
  - 使用 utf8mb4 与严格事务模式，保证一致性与兼容性
  - 建议在高并发场景下启用连接池与只读副本
- 缓存层
  - 本地内存缓存适合开发/小规模场景；生产建议使用 Redis/Memcached
- 静态/媒体文件
  - 生产环境由 Nginx 提供静态/媒体文件，减少应用负载
- 异步任务
  - Celery + Redis 适合后台任务；注意队列与并发配置

## 故障排查指南
- 常见问题定位
  - 数据库连接失败：检查 DB_* 环境变量与网络连通性
  - CORS/CSRF 报错：核对 ALLOWED_HOSTS、CORS_ALLOWED_ORIGINS、CSRF Cookie 策略
  - JWT 认证失败：确认 SIGNING_KEY 与算法一致
  - 日志异常：检查 logs 目录权限与文件句柄
- 排查步骤
  - 查看 systemd/journald 日志
  - 使用 curl 验证 API 基础连通性
  - 在本地 runserver 下复现问题，缩小范围

**章节来源**
- [settings.py:325-391](file://backend/settings.py#L325-L391)
- [PROD_DEPLOY_LINUX.md:129-136](file://docs/APP/PROD_DEPLOY_LINUX.md#L129-L136)

## 结论
本配置文档系统化梳理了 TestHub 平台的 Django 配置要点，强调了环境变量驱动的安全策略、开发与生产的差异化配置、以及与 Channels/Celery/Redis 的协同部署。建议在生产环境中严格管理 SECRET_KEY、ALLOWED_HOSTS 与 CORS 源，结合 Nginx 与 systemd 实现稳定可靠的线上运行。

## 附录
- 环境变量清单（摘自生产部署文档）
  - DEBUG、SECRET_KEY、ALLOWED_HOSTS、DB_NAME、DB_USER、DB_PASSWORD、DB_HOST、DB_PORT、REDIS_URL
- Secret Key 生成脚本
  - 可使用文档中的脚本生成安全的 SECRET_KEY

**章节来源**
- [PROD_DEPLOY_LINUX.md:52-64](file://docs/APP/PROD_DEPLOY_LINUX.md#L52-L64)
- [key.py:1-5](file://docs/key.py#L1-L5)