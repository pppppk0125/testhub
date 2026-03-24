---
trigger: glob
glob: *.java
---

# Java编码规则

## 命名规范

| 对象 | 规则 | 示例 |
|------|------|------|
| Service实现类 | `{业务对象}ServiceImpl` | `CartServiceImpl` |
| Manager类 | `{功能}Manager` | `CacheManager` |
| Cache类 | `{业务对象}Cache` | `UserCache` |
| 工具类 | `{功能}Utils` | `JsonUtils` |
| 业务异常 | `{业务域}BussinessException` | `CartBussinessException` |

**方法前缀语义**

| 前缀 | 含义 | 示例 |
|------|------|------|
| `query` | 查询多条 | `queryCartList` |
| `get` | 获取单个 | `getCartById` |
| `add` | 新增 | `addCartItem` |
| `update` | 更新 | `updateCartNum` |
| `delete` | 删除 | `deleteCartItem` |
| `is/has` | 布尔判断 | `isValid`, `hasPermission` |

**变量与常量**

| 类型 | 规则 | 示例 |
|------|------|------|
| 变量 | 小驼峰 | `userId`, `cartList` |
| 常量 | 全大写下划线 | `MAX_RETRY_COUNT`, `CART_CACHE_KEY` |

## 异常处理

```java
// ✅ 抛出业务异常
if (cart == null) {
    throw new CartBussinessException(CartBussinessCode.CART_NOT_FOUND);
}

// ✅ 捕获转换并记录日志
try {
    rpcService.call();
} catch (Exception e) {
    log.error("调用失败, param={}", param, e);
    throw new CartBussinessException(CartBussinessCode.RPC_CALL_FAIL);
}
```

## 日志规范

```java
// ✅ 使用MyLogger
private static final MyLogger log = LogFactory.getLogger(CartServiceImpl.class);
```

| 级别 | 场景 | 示例 |
|------|------|------|
| `info` | 正常业务流程 | `log.info("加购成功, userId={}", userId)` |
| `warn` | 降级/兜底 | `log.warn("调用失败,使用缓存降级, skuId={}", skuId)` |
| `error` | 异常堆栈 | `log.error("更新失败, userId={}", userId, e)` |

**日志禁忌**: 禁止`System.out`、禁止字符串拼接、禁止循环中打日志、敏感信息需脱敏

## 并发编程

```java
// ✅ 使用线程池
@Autowired
private MyThreadPool myThreadPool;
myThreadPool.getCoreThreadPool().execute(() -> { });

// ✅ 分布式锁完整模式
String lockKey = "cart:" + userId + ":" + skuId;
Lock lock = myRedis.getLock(lockKey);
boolean locked = lock.tryLock(2000, 10000);
if (!locked) {
    throw new CartBussinessException(CartBussinessCode.LOCK_FAIL);
}
try {
    // 业务逻辑
} finally {
    lock.unLock();
}

// ✅ CompletableFuture指定线程池
CompletableFuture.supplyAsync(() -> {
    return goodsService.getSkuDetail(skuId);
}, myThreadPool.getCoreThreadPool());
```

## 集合与Stream

```java
// ✅ 空集合判断
if (CollectionUtils.isEmpty(cartList)) {
    return Collections.emptyList();
}

// ✅ Stream链式调用
List<Long> skuIds = cartList.stream()
    .filter(cart -> cart.getSkuNum() > 0)
    .map(ShoppingCart::getSkuId)
    .collect(Collectors.toList());
```

## 性能优化

```java
// ❌ 错误: 循环中调用RPC
for (Cart cart : cartList) {
    SkuDetail detail = goodsService.getSkuDetail(cart.getSkuId());
}

// ✅ 正确: 批量查询
List<Long> skuIds = cartList.stream()
    .map(ShoppingCart::getSkuId)
    .collect(Collectors.toList());
List<SkuDetail> detailList = goodsService.batchGetSkuDetail(skuIds);

// ✅ 缓存使用模式
Long skuNum = userShoppingCartCache.getCommonCartSkuNumCache(userId, shopId, spuId);
if (skuNum != null) {
    return skuNum;
}
skuNum = shoppingCartMapper.countSkuNum(userId, shopId, spuId);
userShoppingCartCache.setCommonCartSkuNumCache(userId, shopId, spuId, skuNum);
```

## 对象拷贝规范

### 浅拷贝参数一致性

⚠️ **使用 BeanUtils.copyProperties 或类似工具进行对象拷贝时，必须确保源对象和目标对象的同名字段类型一致。**

**正确做法**：
```java
// ✅ 同名字段类型一致
public class SourceDTO {
    private Long userId;    // Long 类型
    private String name;    // String 类型
}

public class TargetVO {
    private Long userId;    // Long 类型 - 与 SourceDTO 一致
    private String name;    // String 类型 - 与 SourceDTO 一致
}

// 拷贝安全
SourceDTO source = new SourceDTO();
TargetVO target = new TargetVO();
BeanUtils.copyProperties(source, target);
```

**错误做法**：
```java
// ❌ 同名字段类型不一致
public class SourceDTO {
    private Long userId;    // Long 类型
}

public class TargetVO {
    private String userId;  // String 类型 - 与 SourceDTO 不一致！
}

// 拷贝会导致类型转换错误或数据丢失
SourceDTO source = new SourceDTO();
source.setUserId(12345L);
TargetVO target = new TargetVO();
BeanUtils.copyProperties(source, target);
// target.getUserId() 可能为 null 或报错
```

### 拷贝工具选择

| 场景 | 推荐工具 | 说明 |
|------|----------|------|
| 同类型对象拷贝 | BeanUtils.copyProperties | 字段名和类型完全一致 |
| 不同类型对象映射 | MapStruct | 显式定义字段映射关系 |
| 复杂类型转换 | 手动转换 | 使用 Builder 模式或工厂方法 |

```java
// ✅ 使用 MapStruct 处理字段名相同但类型不同的情况
@Mapper
public interface UserConverter {
    @Mapping(source = "userId", target = "userId", qualifiedByName = "longToString")
    TargetVO toTargetVO(SourceDTO source);
    
    @Named("longToString")
    default String longToString(Long value) {
        return value != null ? value.toString() : null;
    }
}
```

## 代码注释

```java
/**
 * 购物车服务实现类
 * @author wei.dong
 * @date 2024-01-15
 */
public class CartServiceImpl implements CartService { }

/**
 * 批量添加商品到购物车
 * @param userId 用户ID
 * @param shopId 店铺ID
 * @param skuIds SKU ID列表
 * @throws CartBussinessException 业务异常
 */
public void batchAddToCart(Long userId, Long shopId, List<Long> skuIds) { }
```

## 安全编码

```java
// ✅ SQL参数化查询
@Select("SELECT * FROM cart WHERE user_id = #{userId}")
List<Cart> selectByUserId(@Param("userId") Long userId);

// ✅ 入参校验
if (reqDTO.getUserId() == null || reqDTO.getSkuId() == null) {
    throw new CartBussinessException(CartBussinessCode.ILLEGAL_PARAM);
}
```

## MyBatis Plus规范

```java
// ✅ LambdaQueryWrapper类型安全
new LambdaQueryWrapper<ShoppingCart>()
    .eq(ShoppingCart::getUserId, userId)
    .eqIfPresent(ShoppingCart::getStatus, status);

// ✅ 继承BaseMapper
public interface ShoppingCartMapper extends BaseMapper<ShoppingCart> { }
```

| 规范项 | 说明 |
|--------|------|
| 条件构造器 | 必须使用`LambdaQueryWrapper`/`LambdaUpdateWrapper` |
| 空值处理 | 使用`eqIfPresent`、`likeIfPresent`等扩展方法 |
| Mapper继承 | 所有Mapper继承`BaseMapper<T>`，简单CRUD禁止手写XML |
| Repository层 | 推荐封装数据访问逻辑，与Service解耦 |

## 详细规范

**规范优先级**：项目定制 > 公共规范（冲突时以定制为准）

| 规范类型 | 项目定制（若存在） | 公共规范 |
|----------|----------|----------|
| Java编码 | [/doc/standard/Java编码规范.md](/doc/standard/Java编码规范.md) | [/wiki/standard/Java编码规范.md](/wiki/standard/Java编码规范.md) |
| 分层架构 | [/doc/standard/Java分层架构规范.md](/doc/standard/Java分层架构规范.md) | [/wiki/standard/Java分层架构规范.md](/wiki/standard/Java分层架构规范.md) |
| RPC服务 | [/doc/standard/RPC服务设计规范.md](/doc/standard/RPC服务设计规范.md) | [/wiki/standard/RPC服务设计规范.md](/wiki/standard/RPC服务设计规范.md) |
| 缓存设计 | [/doc/standard/缓存设计规范.md](/doc/standard/缓存设计规范.md) | [/wiki/standard/缓存设计规范.md](/wiki/standard/缓存设计规范.md) |
| 接口设计 | [/doc/standard/接口设计规范.md](/doc/standard/接口设计规范.md) | [/wiki/standard/接口设计规范.md](/wiki/standard/接口设计规范.md) |
| MQ设计 | [/doc/standard/MQ设计规范.md](/doc/standard/MQ设计规范.md) | [/wiki/standard/MQ设计规范.md](/wiki/standard/MQ设计规范.md) |
