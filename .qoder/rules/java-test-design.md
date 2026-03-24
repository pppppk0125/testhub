---
trigger: glob
glob: *Test.java
---

# Java 测试规则

## 测试类型选择

| 类型 | 注解 | 适用场景 |
|-----|------|---------|
| **单元测试** | `@RunWith(MockitoJUnitRunner.class)` | 纯业务逻辑，无外部依赖 |
| **集成测试** | 继承 `BaseTest` | 涉及数据库/缓存/事务 |

**选择原则**：需要验证数据库/缓存/事务 → 集成测试；否则 → 单元测试

---

## 单元测试

### 基本结构

```java
@RunWith(MockitoJUnitRunner.class)
public class OrderServiceUnitTest {
    
    @InjectMocks
    private OrderServiceImpl orderService;
    
    @Mock
    private OrderMapper orderMapper;
    
    @Mock
    private UserService userService;  // Dubbo服务
    
    @Test
    public void testCalculateDiscount_VipUser() {
        // Arrange
        User vipUser = new User();
        vipUser.setId(1L);
        vipUser.setVipLevel(VipLevel.GOLD);
        
        Mockito.when(userService.getUserById(1L)).thenReturn(vipUser);
        
        // Act
        BigDecimal discount = orderService.calculateDiscount(1L, order);
        
        // Assert
        Assert.assertEquals(new BigDecimal("800"), discount);
    }
}
```

### 依赖处理

| 依赖类型 | 处理方式 |
|---------|---------|
| Mapper/Service/Dubbo/Redis/MQ | `@Mock` |
| 被测对象 | `@InjectMocks` |

---

## 集成测试

### 基类模板

```java
@SpringBootTest(classes = XxxApplication.class)
@RunWith(SpringJUnit4ClassRunner.class)
@TestPropertySource(properties = {
        "spring.application.name=xxx",
        "configAddr=newtest-nacos.ifengqun.com:80",
        "discoveryAddr=newtest-nacos.ifengqun.com:80",
        "configNamespace=test",
        "spring.profiles.active=test"
})
public class BaseTest { }
```

### 依赖处理

| 依赖类型 | 处理方式 | 说明 |
|---------|---------|------|
| MySQL/Redis | `@Autowired` | 使用真实基础设施 |
| Dubbo/HTTP/MQ | `@MockBean`（推荐） | Mock外部不稳定依赖，非强制 |

### 示例

```java
public class OrderServiceTest extends BaseTest {
    
    @Autowired
    private OrderService orderService;
    
    @Autowired
    private OrderMapper orderMapper;
    
    @MockBean
    private UserService userService;
    
    @Before
    public void clean() {
        // 清理测试数据
        orderMapper.delete(new QueryWrapper<Order>().eq("user_id", TEST_USER_ID));
        Mockito.when(userService.getUserById(anyLong())).thenReturn(mockUser);
    }
    
    @Test
    public void testCreateOrder_WithDatabase() {
        Order order = orderService.createOrder(cmd);
        
        Assert.assertNotNull(order.getId());
        Order dbOrder = orderMapper.selectById(order.getId());
        Assert.assertEquals(TEST_USER_ID, dbOrder.getUserId());
    }
}
```

---

## 命名规范

### 类名

| 测试类型 | 命名规则 | 示例 |
|---------|---------|------|
| 单元测试 | `[被测类]UnitTest` | `OrderServiceUnitTest` |
| 集成测试 | `[被测类]Test` | `OrderServiceTest` |

### 方法名

格式：`test + [方法名] + [_场景描述]`

```java
@Test
public void testLogin() { }

@Test
public void testUpdateDevice_WithNullParameter() { }
```

---

## 编写检查点

### 测试结构要求
- 遵循 **AAA 模式**: Arrange (准备数据) → Act (执行方法) → Assert (验证结果)
- 使用 `@Before` 初始化测试数据和 Mock 行为
- 为复杂场景添加 JavaDoc 注释说明测试意图

### 断言验证
- 使用 `Assert.assertXxx()` 验证返回值
- 使用 `Mockito.verify()` 验证方法调用次数和参数

### 集成测试数据管理

```java
@Before
public void clean() {
    // 测试前清理
    orderMapper.delete(...);
}

@After
public void tearDown() {
    // 测试后清理
    orderMapper.delete(...);
}
```

---

## AI 单元测试执行规则

### 自动化测试执行
- ✅ **必须**在编写完测试用例时，询问用户是否需要跑单元测试
- ✅ **必须**在工程根目录执行 Maven 测试命令
- ✅ 测试命令格式: `cd [工程根目录] && mvn test -Dtest=[测试类全限定名] -DfailIfNoTests=false`
- ✅ 示例: `cd /Users/jensen/Projects/fengqun/meiji-supplier && mvn test -Dtest=com.meiji.supplier.service.impl.ZmServiceImplTest -DfailIfNoTests=false`

### 测试执行要点
- 需要切换到当前工程的根目录（包含 pom.xml 的目录）
- 使用 `-Dtest` 参数指定测试类的完整包路径
- 添加 `-DfailIfNoTests=false` 避免找不到测试时报错
- 测试失败时需要分析错误日志
- 如果测试报错，需要跟用户确认是否需要修复测试用例，并提供解决方案

---

## 附录：Mockito速查

```java
// 设置返回值
Mockito.when(service.method(param)).thenReturn(result);

// 验证调用
Mockito.verify(service).method(param);
Mockito.verify(service, Mockito.times(2)).method(param);

// 参数匹配器
Mockito.any() / anyLong() / anyString() / eq(value)
```

---

## 详细规范

**规范优先级**：项目定制 > 公共规范（冲突时以定制为准）

| 规范类型 | 项目定制（若存在） | 公共规范 |
|----------|----------|----------|
| Java测试 | [/doc/standard/Java测试规范.md](/doc/standard/Java测试规范.md) | [/wiki/standard/Java测试规范.md](/wiki/standard/Java测试规范.md) |