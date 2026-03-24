---
trigger: glob
glob: *.py
---

# Python编码规则

## 命名规范

| 对象 | 规则 | 示例 |
|------|------|------|
| 模块 | snake_case | `user_service.py` |
| 包 | 全小写 | `services`, `utils` |
| 类 | PascalCase | `UserService`, `OrderNotFoundError` |
| 函数 | snake_case | `get_user_by_id()`, `list_orders()` |
| 变量 | snake_case | `user_id`, `order_list` |
| 常量 | 全大写 | `MAX_RETRY_COUNT` |

**函数前缀语义**

| 前缀 | 含义 | 示例 |
|------|------|------|
| `get_` | 获取单个 | `get_user_by_id()` |
| `list_`/`query_` | 查询多条 | `list_projects()` |
| `create_`/`add_` | 新增 | `create_order()` |
| `update_` | 更新 | `update_user_info()` |
| `delete_`/`remove_` | 删除 | `delete_order()` |
| `is_`/`has_` | 布尔判断 | `is_valid()` |

## 类型注解

```python
# ✅ 公共函数必须添加类型注解
def get_user_by_id(user_id: int) -> User | None:
    pass

def list_users(page: int = 1, size: int = 20) -> list[User]:
    pass
```

## 异常处理

```python
# ✅ 定义业务异常
class BusinessError(Exception):
    def __init__(self, code: str, message: str):
        self.code = code
        self.message = message

# ✅ 细粒度捕获并记录日志
try:
    process_order(order_id)
except OrderNotFoundError as e:
    logger.warning(f"订单不存在: {e}")
    raise
except Exception as e:
    logger.error(f"处理订单异常: {e}", exc_info=True)
    raise BusinessError("PROCESS_ERROR", "订单处理失败")
```

## 日志规范

```python
# ✅ 使用logging或loguru
import logging
logger = logging.getLogger(__name__)

# 或
from loguru import logger
```

| 级别 | 场景 | 示例 |
|------|------|------|
| `INFO` | 关键业务流程 | `logger.info(f"创建订单, user_id={user_id}")` |
| `WARNING` | 降级/兼容处理 | `logger.warning(f"缓存未命中")` |
| `ERROR` | 异常堆栈 | `logger.error(f"处理失败", exc_info=True)` |

**日志禁忌**: 禁止`print`、禁止循环中打日志

## 性能优化

```python
# ❌ 错误: 循环中调用IO
for user_id in user_ids:
    user = user_repository.find_by_id(user_id)

# ✅ 正确: 批量查询
users = user_repository.find_by_ids(user_ids)

# ✅ 正确: 生成器分批处理
def get_all_users() -> Iterator[User]:
    yield from session.query(User).yield_per(1000)
```

## 安全编码

```python
# ❌ 错误: 字符串拼接
sql = f"SELECT * FROM users WHERE id = {user_id}"

# ✅ 正确: 参数化查询
user = session.query(User).filter(User.id == user_id).first()

# ✅ 正确: 使用Pydantic校验
from pydantic import BaseModel, validator

class CreateUserRequest(BaseModel):
    name: str
    
    @validator("name")
    def name_must_not_empty(cls, v):
        if not v or not v.strip():
            raise ValueError("用户名不能为空")
        return v.strip()

# ✅ 正确: 敏感信息使用环境变量
import os
SECRET_KEY = os.environ.get("SECRET_KEY")
```

## SQLAlchemy/ORM规范

```python
from sqlalchemy import select

# ✅ 正确: ORM风格查询，类型安全
stmt = select(User).where(User.id == user_id)
user = session.execute(stmt).scalar_one_or_none()

# ✅ 正确: 先检查再拼接条件
def query_users(name: str | None = None, status: int | None = None) -> list[User]:
    stmt = select(User)
    if name is not None:
        stmt = stmt.where(User.name.like(f"%{name}%"))
    if status is not None:
        stmt = stmt.where(User.status == status)
    return session.execute(stmt).scalars().all()

# ✅ 正确: Repository封装数据访问
class UserRepository:
    def __init__(self, session: Session):
        self._session = session
    
    def find_by_id(self, user_id: int) -> User | None:
        return self._session.get(User, user_id)
```

## 代码风格

**导入顺序**

```python
# 标准库
import os
from datetime import datetime

# 第三方库
from fastapi import APIRouter
from pydantic import BaseModel

# 本地模块
from app.models.user import User
```

**格式要求**

| 项目 | 规则 |
|------|------|
| 缩进 | 4个空格，禁止Tab |
| 行长度 | 不超过88字符(Black默认) |
| 空行 | 顶层定义间2空行，方法间1空行 |

## 注释规范

```python
def update_user_info(user_id: int, name: str | None = None) -> User:
    """
    更新用户信息
    
    Args:
        user_id: 用户ID
        name: 用户名称,可选
    
    Returns:
        更新后的用户对象
    
    Raises:
        UserNotFoundError: 当用户不存在时抛出
    """
    pass
```

## 详细规范

**规范优先级**：项目定制 > 公共规范（冲突时以定制为准）

| 规范类型 | 项目定制（若存在） | 公共规范 |
|----------|----------|----------|
| Python编码 | [/doc/standard/Python编码规范.md](/doc/standard/Python编码规范.md) | [/wiki/standard/Python编码规范.md](/wiki/standard/Python编码规范.md) |