# API接口文档

<cite>
**本文档引用的文件**
- [apps/data_factory/views.py](file://apps/data_factory/views.py)
- [apps/data_factory/urls.py](file://apps/data_factory/urls.py)
- [apps/data_factory/models.py](file://apps/data_factory/models.py)
- [apps/data_factory/serializers.py](file://apps/data_factory/serializers.py)
- [apps/data_factory/tool_list.py](file://apps/data_factory/tool_list.py)
- [apps/data_factory/tools/string_tools.py](file://apps/data_factory/tools/string_tools.py)
- [apps/data_factory/tools/encoding_tools.py](file://apps/data_factory/tools/encoding_tools.py)
- [apps/data_factory/tools/random_tools.py](file://apps/data_factory/tools/random_tools.py)
- [apps/data_factory/tools/encryption_tools.py](file://apps/data_factory/tools/encryption_tools.py)
- [apps/data_factory/tools/json_tools.py](file://apps/data_factory/tools/json_tools.py)
- [apps/data_factory/tools/crontab_tools.py](file://apps/data_factory/tools/crontab_tools.py)
- [apps/data_factory/tools/test_data_tools.py](file://apps/data_factory/tools/test_data_tools.py)
- [apps/data_factory/tools/unified_credit_code.py](file://apps/data_factory/tools/unified_credit_code.py)
- [apps/data_factory/tools/china_bank_card.py](file://apps/data_factory/tools/china_bank_card.py)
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

## 简介

数据工厂 API 是一个基于 Django REST Framework 的数据处理工具平台，提供了丰富的数据生成、转换、验证和管理功能。该系统支持多种数据处理工具，包括字符串处理、编码转换、随机数据生成、加密解密、JSON处理、Crontab表达式管理和测试数据生成等。

主要特性：
- 多类别数据处理工具（129个工具）
- 实时工具执行和结果缓存
- 用户使用记录和标签管理
- 分页查询和过滤功能
- 统计分析和历史记录管理

## 项目结构

数据工厂模块采用标准的 Django 应用结构，主要包含以下核心组件：

```mermaid
graph TB
subgraph "数据工厂模块结构"
A[views.py<br/>视图控制器]
B[urls.py<br/>路由配置]
C[models.py<br/>数据模型]
D[serializers.py<br/>序列化器]
E[tool_list.py<br/>工具清单]
subgraph "工具模块"
F[string_tools.py<br/>字符串工具]
G[encoding_tools.py<br/>编码工具]
H[random_tools.py<br/>随机工具]
I[encryption_tools.py<br/>加密工具]
J[json_tools.py<br/>JSON工具]
K[crontab_tools.py<br/>Crontab工具]
L[test_data_tools.py<br/>测试数据工具]
M[china_bank_card.py<br/>银行卡工具]
N[unified_credit_code.py<br/>统一信用代码工具]
end
A --> C
A --> D
A --> E
A --> F
A --> G
A --> H
A --> I
A --> J
A --> K
A --> L
A --> M
A --> N
end
```

**图表来源**
- [apps/data_factory/views.py:1-1152](file://apps/data_factory/views.py#L1-L1152)
- [apps/data_factory/urls.py:1-11](file://apps/data_factory/urls.py#L1-L11)

**章节来源**
- [apps/data_factory/views.py:1-1152](file://apps/data_factory/views.py#L1-L1152)
- [apps/data_factory/urls.py:1-11](file://apps/data_factory/urls.py#L1-L11)

## 核心组件

### 数据模型设计

数据工厂使用 Django ORM 进行数据持久化，核心模型包括数据工厂记录模型：

```mermaid
classDiagram
class DataFactoryRecord {
+BigIntegerField id
+ForeignKey user
+CharField tool_name
+CharField tool_category
+CharField tool_scenario
+JSONField input_data
+JSONField output_data
+BooleanField is_saved
+JSONField tags
+DateTimeField created_at
+DateTimeField updated_at
+Meta indexes
+Meta ordering
}
class User {
+CharField username
+CharField email
+CharField password
}
DataFactoryRecord --> User : "belongs to"
```

**图表来源**
- [apps/data_factory/models.py:7-58](file://apps/data_factory/models.py#L7-L58)

### 工具分类体系

系统支持7个主要工具分类，每个分类包含特定功能的工具集合：

| 分类 | 工具数量 | 主要功能 |
|------|----------|----------|
| test_data | 12个 | 测试数据生成（姓名、电话、地址、身份证等） |
| json | 8个 | JSON数据处理和转换 |
| string | 10个 | 字符串操作和格式化 |
| encoding | 18个 | 编码转换和数据格式化 |
| random | 12个 | 随机数据生成 |
| encryption | 12个 | 加密解密和哈希处理 |
| crontab | 4个 | 定时任务表达式管理 |

**章节来源**
- [apps/data_factory/models.py:10-28](file://apps/data_factory/models.py#L10-L28)
- [apps/data_factory/tool_list.py:77-129](file://apps/data_factory/tool_list.py#L77-L129)

## 架构概览

数据工厂 API 采用典型的三层架构设计：

```mermaid
graph TB
subgraph "客户端层"
A[前端应用]
B[API客户端]
C[自动化测试工具]
end
subgraph "API网关层"
D[REST Framework]
E[认证中间件]
F[权限控制]
end
subgraph "业务逻辑层"
G[DataFactoryViewSet]
H[工具执行引擎]
I[缓存管理器]
end
subgraph "数据访问层"
J[Django ORM]
K[数据库]
L[Redis缓存]
end
A --> D
B --> D
C --> D
D --> E
E --> F
F --> G
G --> H
G --> I
H --> J
I --> L
J --> K
```

**图表来源**
- [apps/data_factory/views.py:44-1152](file://apps/data_factory/views.py#L44-L1152)
- [apps/data_factory/urls.py:1-11](file://apps/data_factory/urls.py#L1-L11)

## 详细组件分析

### 视图控制器架构

DataFactoryViewSet 是整个系统的控制器核心，继承自 DRF 的 ModelViewSet，提供了完整的 CRUD 操作和自定义功能：

```mermaid
classDiagram
class DataFactoryViewSet {
+DataFactoryPagination pagination_class
+get_queryset() QuerySet
+filter_queryset(QuerySet) QuerySet
+list(Request) Response
+create(Request) Response
+destroy(Request) Response
+execute_tool(str, str, dict) dict
+clear_user_cache(int) void
+categories(Request) Response
+tags(Request) Response
+batch_generate(Request) Response
+statistics(Request) Response
+download_static_file(Request) Response
+variable_functions(Request) Response
}
class ToolExecuteSerializer {
+CharField tool_name
+CharField tool_category
+CharField tool_scenario
+JSONField input_data
+BooleanField is_saved
+ListField tags
}
class DataFactoryRecordSerializer {
+CharField user_name
+CharField tool_category_display
+CharField tool_scenario_display
+SerializerMethodField tool_name_display
}
DataFactoryViewSet --> ToolExecuteSerializer
DataFactoryViewSet --> DataFactoryRecordSerializer
```

**图表来源**
- [apps/data_factory/views.py:44-1152](file://apps/data_factory/views.py#L44-L1152)
- [apps/data_factory/serializers.py:6-43](file://apps/data_factory/serializers.py#L6-L43)

### 工具执行流程

系统采用策略模式实现工具执行，根据工具分类动态调用相应的工具类：

```mermaid
sequenceDiagram
participant Client as 客户端
participant View as DataFactoryViewSet
participant Serializer as ToolExecuteSerializer
participant Engine as 工具执行引擎
participant Tools as 工具类
Client->>View : POST /data-factory/
View->>Serializer : 验证请求数据
Serializer-->>View : 验证通过
View->>Engine : execute_tool(tool_name, category, input_data)
alt 字符串工具
Engine->>Tools : StringTools
else 编码工具
Engine->>Tools : EncodingTools
else 随机工具
Engine->>Tools : RandomTools
else 加密工具
Engine->>Tools : EncryptionTools
else JSON工具
Engine->>Tools : JsonTools
else Crontab工具
Engine->>Tools : CrontabTools
else 测试数据工具
Engine->>Tools : TestDataTools
end
Tools-->>Engine : 返回处理结果
Engine-->>View : 返回工具执行结果
View-->>Client : 返回响应数据
```

**图表来源**
- [apps/data_factory/views.py:210-523](file://apps/data_factory/views.py#L210-L523)
- [apps/data_factory/tools/string_tools.py:20-236](file://apps/data_factory/tools/string_tools.py#L20-L236)
- [apps/data_factory/tools/encoding_tools.py:60-656](file://apps/data_factory/tools/encoding_tools.py#L60-L656)

### 缓存策略

系统实现了多层次的缓存策略来提升性能：

```mermaid
flowchart TD
A[请求到达] --> B{检查缓存键}
B --> |存在且有效| C[返回缓存数据]
B --> |不存在或过期| D[执行业务逻辑]
D --> E[生成缓存键]
E --> F[存储到缓存]
F --> G[返回响应数据]
H[数据变更] --> I[清除相关缓存]
I --> J[清理用户缓存]
J --> K[清理历史记录缓存]
K --> L[等待自动过期]
```

**图表来源**
- [apps/data_factory/views.py:77-117](file://apps/data_factory/views.py#L77-L117)
- [apps/data_factory/views.py:182-209](file://apps/data_factory/views.py#L182-L209)

**章节来源**
- [apps/data_factory/views.py:37-1152](file://apps/data_factory/views.py#L37-L1152)

### API 接口规范

#### 基础信息

- **基础URL**: `/data-factory/`
- **认证方式**: Token 认证
- **权限控制**: 需要登录用户
- **分页**: 默认每页10条记录，最大100条

#### 工具执行接口

**POST /data-factory/**
- **功能**: 执行数据处理工具
- **请求参数**:
  - `tool_name`: 工具名称 (必填)
  - `tool_category`: 工具分类 (必填)
  - `tool_scenario`: 使用场景 (必填)
  - `input_data`: 输入数据 (必填)
  - `is_saved`: 是否保存记录 (可选，默认true)
  - `tags`: 标签列表 (可选)

- **响应数据**:
  - `result`: 工具执行结果
  - `record_id`: 记录ID (当is_saved=true时)
  - `created_at`: 创建时间 (当is_saved=true时)

**章节来源**
- [apps/data_factory/views.py:119-157](file://apps/data_factory/views.py#L119-L157)
- [apps/data_factory/serializers.py:35-43](file://apps/data_factory/serializers.py#L35-L43)

#### 工具列表接口

**GET /data-factory/categories/**
- **功能**: 获取所有工具分类和工具列表
- **响应数据**:
  - `categories`: 工具分类数组
  - `total_tools`: 工具总数

**GET /data-factory/tags/**
- **功能**: 获取用户的所有标签
- **响应数据**:
  - `tags`: 标签数组
  - `count`: 标签数量

**章节来源**
- [apps/data_factory/views.py:524-595](file://apps/data_factory/views.py#L524-L595)

#### 批量处理接口

**POST /data-factory/batch_generate/**
- **功能**: 批量生成数据
- **请求参数**:
  - `tool_name`: 工具名称 (必填)
  - `tool_category`: 工具分类 (必填)
  - `tool_scenario`: 使用场景 (必填)
  - `count`: 生成数量 (可选，默认10)
  - `input_data`: 输入数据 (可选)

- **响应数据**:
  - `results`: 结果数组
  - `count`: 实际生成数量
  - `total_requested`: 请求的总数量

**章节来源**
- [apps/data_factory/views.py:597-680](file://apps/data_factory/views.py#L597-L680)

#### 统计分析接口

**GET /data-factory/statistics/**
- **功能**: 获取用户使用统计
- **响应数据**:
  - `total_records`: 总记录数
  - `category_stats`: 分类统计
  - `scenario_stats`: 场景统计
  - `recent_tools`: 最近使用工具

**章节来源**
- [apps/data_factory/views.py:681-761](file://apps/data_factory/views.py#L681-L761)

#### 变量函数接口

**GET /data-factory/variable_functions/**
- **功能**: 获取变量函数列表（用于变量助手）
- **响应数据**: 函数语法模板和示例

**章节来源**
- [apps/data_factory/views.py:819-1152](file://apps/data_factory/views.py#L819-L1152)

#### 文件下载接口

**GET /data-factory/download_static_file/**
- **功能**: 下载静态文件（如二维码、条形码）
- **请求参数**:
  - `filename`: 文件名 (必填)

- **响应**: 文件内容或错误信息

**章节来源**
- [apps/data_factory/views.py:762-818](file://apps/data_factory/views.py#L762-L818)

### 错误处理机制

系统实现了完善的错误处理机制：

```mermaid
flowchart TD
A[请求处理] --> B{验证请求数据}
B --> |验证失败| C[返回400错误]
B --> |验证通过| D[执行业务逻辑]
D --> E{业务逻辑异常}
E --> |异常| F[记录错误日志]
F --> G[返回500错误]
E --> |正常| H[返回成功响应]
I[缓存异常] --> J[记录警告日志]
J --> K[继续执行业务逻辑]
```

**图表来源**
- [apps/data_factory/views.py:115-117](file://apps/data_factory/views.py#L115-L117)
- [apps/data_factory/views.py:175-181](file://apps/data_factory/views.py#L175-L181)

**章节来源**
- [apps/data_factory/views.py:115-181](file://apps/data_factory/views.py#L115-L181)

## 依赖分析

### 外部依赖

数据工厂模块依赖以下外部库：

```mermaid
graph TB
subgraph "核心依赖"
A[Django]
B[DRF (Django REST Framework)]
C[Django REST Framework Simple JWT]
D[django-cors-headers]
end
subgraph "工具依赖"
E[pycryptodome]
F[pyjwt]
G[qrcode]
H[pyzbar]
I[barcode]
J[fakerx]
end
subgraph "数据处理依赖"
K[croniter]
L[jsonpath_ng]
M[yaml]
end
subgraph "缓存依赖"
N[django-redis-cache]
end
A --> B
B --> C
B --> D
B --> E
E --> F
E --> G
E --> H
E --> I
E --> J
E --> K
E --> L
E --> M
A --> N
```

**图表来源**
- [apps/data_factory/tools/encoding_tools.py:20-56](file://apps/data_factory/tools/encoding_tools.py#L20-L56)
- [apps/data_factory/tools/encryption_tools.py:16-25](file://apps/data_factory/tools/encryption_tools.py#L16-L25)
- [apps/data_factory/tools/json_tools.py:20-25](file://apps/data_factory/tools/json_tools.py#L20-L25)
- [apps/data_factory/tools/crontab_tools.py:59-77](file://apps/data_factory/tools/crontab_tools.py#L59-L77)

### 内部依赖关系

```mermaid
graph TD
A[DataFactoryViewSet] --> B[DataFactoryRecord]
A --> C[ToolExecuteSerializer]
A --> D[DataFactoryRecordSerializer]
A --> E[StringTools]
A --> F[EncodingTools]
A --> G[RandomTools]
A --> H[EncryptionTools]
A --> I[JsonTools]
A --> J[CrontabTools]
A --> K[TestDataTools]
A --> L[工具列表]
M[StringTools] --> N[正则表达式]
O[EncodingTools] --> P[Base64编码]
O --> Q[JWT解码]
O --> R[二维码生成]
S[EncryptionTools] --> T[AES加密]
U[JsonTools] --> V[JSONPath查询]
W[TestDataTools] --> X[FakerX库]
```

**图表来源**
- [apps/data_factory/views.py:23-34](file://apps/data_factory/views.py#L23-L34)
- [apps/data_factory/tools/string_tools.py:11-17](file://apps/data_factory/tools/string_tools.py#L11-L17)
- [apps/data_factory/tools/encoding_tools.py:11-57](file://apps/data_factory/tools/encoding_tools.py#L11-L57)

**章节来源**
- [apps/data_factory/views.py:1-35](file://apps/data_factory/views.py#L1-L35)
- [apps/data_factory/tools/string_tools.py:1-20](file://apps/data_factory/tools/string_tools.py#L1-L20)

## 性能考虑

### 缓存策略

系统实现了多层次的缓存策略：

1. **用户历史记录缓存**: 3分钟过期
2. **工具分类缓存**: 30分钟过期  
3. **标签缓存**: 5分钟过期
4. **统计信息缓存**: 5分钟过期
5. **批量生成缓存**: 5分钟过期

### 数据库优化

- **复合索引**: 为常用查询字段建立复合索引
- **分页查询**: 默认每页10条，最大100条
- **选择性字段**: 查询时只选择必要字段
- **聚合查询**: 使用数据库聚合减少查询次数

### 异步处理

- **异步工具执行**: 支持异步工具执行
- **缓存清理**: 自动清理相关缓存
- **文件处理**: 图片文件处理使用流式读取

## 故障排除指南

### 常见问题

1. **工具执行失败**
   - 检查工具名称和分类是否正确
   - 验证输入数据格式
   - 查看工具依赖库是否安装

2. **缓存问题**
   - 清理相关缓存键
   - 检查缓存服务器连接
   - 验证缓存键生成逻辑

3. **权限问题**
   - 确认用户认证状态
   - 检查用户权限设置
   - 验证API访问权限

### 调试建议

1. **启用详细日志**
   ```python
   # 在settings中配置
   LOGGING = {
       'version': 1,
       'disable_existing_loggers': False,
       'handlers': {
           'file': {
               'level': 'DEBUG',
               'class': 'logging.FileHandler',
               'filename': 'data_factory.log',
           },
       },
       'loggers': {
           'apps.data_factory': {
               'handlers': ['file'],
               'level': 'DEBUG',
               'propagate': True,
           },
       },
   }
   ```

2. **监控指标**
   - API响应时间
   - 工具执行成功率
   - 缓存命中率
   - 数据库查询性能

**章节来源**
- [apps/data_factory/views.py:115-117](file://apps/data_factory/views.py#L115-L117)
- [apps/data_factory/views.py:175-181](file://apps/data_factory/views.py#L175-L181)

## 结论

数据工厂 API 提供了一个功能完整、性能优良的数据处理平台。通过模块化的架构设计和完善的缓存策略，系统能够高效处理各种数据处理需求。主要优势包括：

1. **功能丰富**: 支持129个专业工具，覆盖数据处理的各个方面
2. **性能优化**: 多层次缓存和数据库优化
3. **易于扩展**: 模块化设计便于添加新工具
4. **安全可靠**: 完善的错误处理和权限控制
5. **开发友好**: 清晰的API文档和错误信息

开发者可以基于此平台快速构建数据处理应用，满足各种测试、开发和生产环境的需求。