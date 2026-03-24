# Python编码评审检查清单

适用于 Django + DRF Python 项目。

| 维度 | 检查项 |
|------|--------|
| **命名** | 模块 snake_case、类 PascalCase、函数/变量 snake_case、常量全大写下划线 |
| **类型注解** | 公共函数必须添加类型注解、复杂类型使用 typing 模块 |
| **异常处理** | 定义业务异常、细粒度捕获、使用 logging 记录、禁止空 except |
| **日志规范** | 使用 logging 或 loguru、正确日志级别、异常包含堆栈、禁止 print |
| **分层架构** | View 无业务逻辑、View 调用 Service、Service 控制事务、禁止跨层调用 |
| **ORM 规范** | 使用 select_related/prefetch_related 优化、批量操作、参数化查询防 SQL 注入 |
| **性能优化** | 避免循环 IO、批量查询、合理使用缓存、耗时操作用 Celery |
| **安全规范** | 参数校验、敏感信息环境变量读取、密码加密存储、数据脱敏 |
| **代码格式** | 4 空格缩进、行长度 88 字符、正确导入顺序 |
| **注释规范** | 模块/类/方法注释完整、Google 风格 docstring |
