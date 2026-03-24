---
trigger: model_decision
description: 在 NestJS + TypeScript 后端微服务项目中生效
---

# NestJS编码规则

## 命名规范

| 对象 | 规则 | 示例 |
|------|------|------|
| Controller | `{name}.controller.ts` | `users.controller.ts` |
| Service | `{name}.service.ts` | `user.service.ts` |
| DTO | `{name}.dto.ts` | `create-user.dto.ts` |
| Entity/PO | `{name}.po.ts` | `user.po.ts` |
| Repository | `{name}.repository.ts` | `user.repository.ts` |
| Repository实现 | `{name}.repository.impl.ts` | `user.repository.impl.ts` |
| Module | `{name}.module.ts` | `user.module.ts` |
| Guard | `{name}.guard.ts` | `auth.guard.ts` |
| Interceptor | `{name}.interceptor.ts` | `response.interceptor.ts` |
| Filter | `{name}.filter.ts` | `all-exceptions.filter.ts` |

**方法前缀语义**

| 前缀 | 含义 | 示例 |
|------|------|------|
| `find` | 查询多条 | `findList` |
| `get` | 获取单个 | `getById` |
| `create` | 新增 | `createUser` |
| `update` | 更新 | `updateProfile` |
| `remove` | 删除 | `removeById` |
| `is/has` | 布尔判断 | `isValid`, `hasPermission` |

**变量与常量**

| 类型 | 规则 | 示例 |
|------|------|------|
| 变量 | 小驼峰 | `userId`, `cartList` |
| 常量 | 全大写下划线 | `MAX_RETRY_COUNT`, `USER_CACHE_KEY` |
| 类名 | 大驼峰 | `UserService`, `CreateUserDto` |
| 接口 | 大驼峰前缀I | `IUserRepository` |

## 分层架构

```
Presentation → Application → Domain
      ↑           ↑
Infrastructure ───┘
```

| 层级 | 职责 | 依赖方向 |
|------|------|----------|
| Domain | 核心业务实体、值对象、仓库接口 | 不依赖任何外部层 |
| App | 应用服务，轻量级服务编排 | 仅依赖 Domain |
| Infra | 实现 Domain 层的仓库和领域服务 | 依赖 Domain |
| Adapter | HTTP/RPC/消息队列适配器 | 依赖 App |

**对象命名**

| 缩写 | 全称 | 层级 | 职责 |
|------|------|------|------|
| DO | Domain Object | Domain | 领域对象，封装业务逻辑 |
| VO | Value Object | Domain | 值对象，不可变、自校验 |
| PO | Persistent Object | Infra | 持久化对象，数据库映射 |
| DTO | Data Transfer Object | App | 数据传输对象，接口交互 |

## 异常处理

```typescript
// ✅ 抛出 HTTP 异常
if (!user) {
  throw new NotFoundException('用户不存在');
}

// ✅ 抛出业务异常
if (user.balance < amount) {
  throw new BusinessException('E2001', '余额不足');
}

// ✅ 捕获转换并记录日志
try {
  await this.rpcService.call();
} catch (error) {
  this.logger.error('调用失败, param=%j', param);
  throw new InternalServerErrorException('服务调用失败');
}
```

**错误码规范**

| 格式 | 说明 | 示例 |
|------|------|------|
| `E{4位数字}` | 业务错误 | `E1001` 用户不存在 |
| `S{4位数字}` | 系统错误 | `S5001` 数据库连接失败 |
| `A{4位数字}` | 认证授权错误 | `A4001` Token 过期 |

## 日志规范

```typescript
// ✅ 注入 Logger
private readonly logger = new Logger(UserService.name);
```

| 级别 | 场景 | 示例 |
|------|------|------|
| `log` | 正常业务流程 | `this.logger.log('用户创建成功, userId=%s', userId)` |
| `warn` | 警告/降级 | `this.logger.warn('缓存未命中, 使用数据库查询')` |
| `error` | 异常堆栈 | `this.logger.error('操作失败, param=%j', param)` |
| `debug` | 调试信息 | `this.logger.debug('进入方法, dto=%j', dto)` |

**日志禁忌**: 禁止 `console.log`、禁止字符串拼接、禁止循环中打日志、敏感信息需脱敏

## 缓存使用

```typescript
// ✅ 缓存读取模式
async getUserById(id: string): Promise<UserDO | null> {
  const cacheKey = `user:info:${id}`;
  const cached = await this.cacheService.get<UserDO>(cacheKey);
  if (cached) return cached;
  
  const user = await this.userRepository.findById(BigInt(id));
  if (user) {
    await this.cacheService.set(cacheKey, user, 3600);
  }
  return user;
}

// ✅ 缓存删除模式
async updateUser(id: string, dto: UpdateUserDto): Promise<void> {
  await this.userRepository.update(id, dto);
  await this.cacheService.del(`user:info:${id}`);
}
```

**Key 命名规范**

| 规则 | 格式 | 示例 |
|------|------|------|
| 缓存 Key | `{业务域}:{对象}:{标识}` | `user:info:12345` |
| 加锁 Key | `{业务域}:lock:{操作}:{标识}` | `order:lock:create:order_123` |

## 分布式锁

```typescript
// ✅ 分布式锁完整模式
const lockKey = `order:lock:create:${orderId}`;
await this.lockService.withLock(lockKey, 10000, async () => {
  // 业务逻辑
  await this.orderService.createOrder(dto);
});
```

## 数据库操作

```typescript
// ✅ 使用 Repository 模式
@Injectable()
export class TypeOrmUserRepository implements IUserRepository {
  constructor(
    @InjectRepository(UserPO)
    private readonly repository: Repository<UserPO>,
  ) {}

  async findById(id: bigint): Promise<UserDO | null> {
    const po = await this.repository.findOne({ where: { id: id.toString() } });
    return po ? po.toModel() : null;
  }
}

// ✅ 参数化查询（防 SQL 注入）
async findUsers(keyword: string) {
  return this.repository
    .createQueryBuilder('user')
    .where('user.nickname LIKE :keyword', { keyword: `%${keyword}%` })
    .getMany();
}
```

## DTO 与验证

```typescript
// ✅ 使用 class-validator 进行输入校验
export class CreateUserDto {
  @IsString()
  @Length(3, 20)
  @Matches(/^[a-zA-Z0-9_]+$/, { message: '用户名只能包含字母、数字、下划线' })
  username: string;

  @IsString()
  @Length(6, 32)
  password: string;

  @IsString()
  @Length(2, 64)
  nickname: string;
}

// ✅ DTO 转换方法
export class UserResponseDto {
  id: string;
  username: string;
  nickname: string;

  static from(user: UserDO): UserResponseDto {
    const dto = new UserResponseDto();
    dto.id = user.id.toString();
    dto.username = user.username;
    dto.nickname = user.nickname;
    return dto;
  }

  static fromList(users: UserDO[]): UserResponseDto[] {
    return users.map(UserResponseDto.from);
  }
}
```

## 响应拦截

```typescript
// ✅ 统一响应格式
{
  "code": "0",
  "msg": "请求成功!",
  "data": {},
  "trace": "abc123def456",
  "timestamp": 1751768114432
}

// ✅ Controller 直接返回业务数据
@Controller('users')
export class UsersController {
  @Get(':id')
  async findById(@Param('id') id: string) {
    return this.userService.findById(id);  // 由拦截器统一包装
  }
}
```

**约束要求**

| 项 | 要求 |
|------|------|
| Controller 返回值 | 直接返回业务数据，由拦截器统一包装 |
| 禁止手动包装 | ❌ 禁止在 Controller/Service 中手动构造 `{ code, msg, data }` |

## 消息队列

```typescript
// ✅ Topic/Tag 命名规范
// Topic: {业务域}_{消息类型}_TOPIC  如: ORDER_EVENT_TOPIC
// Tag: {具体事件}_TAG  如: ORDER_CREATED_TAG

// ✅ 生产者
@Injectable()
export class OrderEventProducer {
  constructor(@Inject(ROCKETMQ_PRODUCER) private producer: Producer) {}

  async sendOrderCreated(order: OrderDO) {
    await this.producer.send({
      topic: 'ORDER_EVENT_TOPIC',
      tag: 'ORDER_CREATED_TAG',
      body: JSON.stringify(order),
    });
  }
}

// ✅ 消费者
@Injectable()
export class OrderEventConsumer implements OnModuleInit, OnModuleDestroy {
  private consumer: SimpleConsumer;

  async onModuleInit() {
    this.consumer = new SimpleConsumer({
      endpoints: 'localhost:8081',
      consumerGroup: 'CID_USER_SERVICE',
    });
    await this.consumer.subscribe('ORDER_EVENT_TOPIC');
    await this.consumer.startup();
  }

  async onModuleDestroy() {
    await this.consumer?.shutdown();
  }
}
```

## 安全编码

```typescript
// ✅ Helmet 安全响应头
app.use(helmet());

// ✅ CORS 配置
app.enableCors({
  origin: process.env.ALLOWED_ORIGINS?.split(',') || false,
  credentials: true,
  methods: ['GET', 'POST', 'PUT', 'DELETE'],
});

// ✅ 全局验证管道
app.useGlobalPipes(new ValidationPipe({
  transform: true,
  whitelist: true,
  forbidNonWhitelisted: true,
}));
```

**安全禁忌**

| 威胁 | 防护措施 |
|------|---------|
| SQL 注入 | 使用 TypeORM Repository / QueryBuilder |
| XSS 攻击 | class-validator 输入过滤 + Helmet |
| 敏感信息泄露 | 日志脱敏 + 数据库加密 |

## 代码注释

```typescript
/**
 * 用户服务
 * 处理用户相关的业务逻辑
 */
@Injectable()
export class UserService { }

/**
 * 根据ID查询用户
 * @param id 用户ID
 * @returns 用户信息
 * @throws NotFoundException 用户不存在时抛出
 */
async findById(id: string): Promise<UserResponseDto> { }
```

## 详细规范

**规范优先级**：项目定制 > 公共规范（冲突时以定制为准）

| 规范类型 | 项目定制（若存在） | 公共规范 |
|----------|----------|----------|
| NestJS编码 | [/doc/standard/Nest编码规范.md](/doc/standard/Nest编码规范.md) | [/wiki/standard/Nest编码规范.md](/wiki/standard/Nest编码规范.md) |