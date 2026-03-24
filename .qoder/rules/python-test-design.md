---
trigger: model_decision
description: 在Python工程中编写单元测试/集成测试类、AI执行测试时生效
---

# Python 测试规则

## 测试类型选择

| 类型 | 基类/装饰器 | 适用场景 |
|------|------------|---------|
| **单元测试** | `unittest.TestCase` + `@patch` | 纯业务逻辑，无外部依赖 |
| **集成测试** | `django.test.TestCase` | 涉及数据库/缓存/事务 |
| **API测试** | `rest_framework.test.APITestCase` | DRF接口测试 |

**选择原则**：需要验证数据库/缓存/事务 → 集成测试；否则 → 单元测试

---

## 单元测试

### 基本结构

```python
from unittest import TestCase
from unittest.mock import Mock, patch
from services.order_service import OrderService


class OrderServiceUnitTest(TestCase):
    """订单服务单元测试"""

    def setUp(self):
        self.order_service = OrderService()
        self.order_service.jenkins_client = Mock(spec=JenkinsClient)

    @patch('services.order_service.UserClient')
    def test_calculate_discount_vip_user(self, mock_user_client):
        """测试VIP用户折扣计算"""
        # Arrange
        mock_user = Mock()
        mock_user.id = 1
        mock_user.vip_level = 'GOLD'
        mock_user_client.get_user_by_id.return_value = mock_user

        # Act
        discount = self.order_service.calculate_discount(user_id=1, order_total=1000)

        # Assert
        self.assertEqual(discount, 800)
        mock_user_client.get_user_by_id.assert_called_once_with(1)

    def test_create_order_with_invalid_params(self):
        """测试无效参数创建订单"""
        with self.assertRaises(ValueError):
            self.order_service.create_order(user_id=None, items=[])
```

### 依赖处理

| 依赖类型 | 处理方式 |
|---------|---------|
| 外部Client/Service | `@patch` 或 `Mock()` |
| 数据库操作 | `Mock()` 返回模拟数据 |
| 被测对象 | `setUp` 中实例化 |

---

## 集成测试

### Django TestCase

```python
from django.test import TestCase
from django.contrib.auth.models import User
from unittest.mock import patch, Mock

from models import Project, Service
from services.project_service import ProjectService


class ProjectServiceTest(TestCase):
    """项目服务集成测试"""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.test_user = User.objects.create_user(username='testuser', email='test@example.com')

    def setUp(self):
        self.project = Project.objects.create(name='Test Project', created_by=self.test_user)

    def tearDown(self):
        Project.objects.all().delete()
        Service.objects.all().delete()

    def test_create_project_success(self):
        """测试项目创建"""
        project = ProjectService.create_project(name='New Project', created_by=self.test_user)

        self.assertIsNotNone(project.id)
        self.assertEqual(project.name, 'New Project')

        db_project = Project.objects.get(id=project.id)
        self.assertEqual(db_project.created_by, self.test_user)

    @patch('services.project_service.JenkinsClient')
    def test_trigger_build_with_mock_external(self, mock_jenkins_class):
        """测试触发构建（Mock外部服务）"""
        mock_client = Mock()
        mock_client.build_job.return_value = 12345
        mock_jenkins_class.return_value = mock_client

        service = Service.objects.create(project=self.project, name='test-service', jenkins_job='test-job')
        result = ProjectService.trigger_build(project_id=self.project.id, service_name='test-service', branch='main')

        self.assertEqual(result['queue_id'], 12345)
        mock_client.build_job.assert_called_once()
```

### DRF API测试

```python
from rest_framework.test import APITestCase, APIClient
from django.contrib.auth.models import User
from models import Project


class ProjectAPITest(APITestCase):
    """项目API集成测试"""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.user = User.objects.create_user(username='apiuser', password='testpass123')

    def setUp(self):
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

    def test_list_projects(self):
        """测试项目列表接口"""
        Project.objects.create(name='Project A', created_by=self.user)
        Project.objects.create(name='Project B', created_by=self.user)

        response = self.client.get('/api/projects/')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data['results']), 2)

    def test_create_project(self):
        """测试创建项目接口"""
        response = self.client.post('/api/projects/', data={'name': 'New Project', 'description': 'Test'}, format='json')

        self.assertEqual(response.status_code, 201)
        self.assertEqual(Project.objects.count(), 1)
        self.assertEqual(response.data['name'], 'New Project')

    def test_create_project_unauthorized(self):
        """测试未授权创建"""
        self.client.force_authenticate(user=None)
        response = self.client.post('/api/projects/', data={'name': 'New Project'}, format='json')

        self.assertEqual(response.status_code, 401)
```

### 依赖处理

| 依赖类型 | 处理方式 | 说明 |
|---------|---------|------|
| MySQL/Redis | 使用真实基础设施 | Django TestCase 自动处理 |
| 外部HTTP/MQ | `@patch` + `Mock` | Mock外部不稳定依赖 |

---

## pytest 风格（可选）

### 基本结构

```python
import pytest
from unittest.mock import Mock, patch
from services.order_service import OrderService


@pytest.fixture
def order_service():
    """订单服务 fixture"""
    service = OrderService()
    service.jenkins_client = Mock()
    return service


@pytest.fixture
def sample_order():
    """示例订单 fixture"""
    return {'user_id': 1, 'items': [{'product_id': 101, 'quantity': 2}], 'total': 1000}


class TestOrderService:
    """订单服务测试"""

    def test_calculate_discount_vip(self, order_service, sample_order):
        """测试VIP折扣"""
        with patch('services.order_service.UserClient') as mock_client:
            mock_client.get_user_by_id.return_value = Mock(vip_level='GOLD')
            discount = order_service.calculate_discount(**sample_order)
            assert discount == 800

    @pytest.mark.parametrize('vip_level,expected_discount', [
        ('GOLD', 800),
        ('SILVER', 900),
        ('NORMAL', 1000),
    ])
    def test_discount_by_vip_level(self, order_service, sample_order, vip_level, expected_discount):
        """参数化测试：不同VIP等级折扣"""
        with patch('services.order_service.UserClient') as mock_client:
            mock_client.get_user_by_id.return_value = Mock(vip_level=vip_level)
            discount = order_service.calculate_discount(**sample_order)
            assert discount == expected_discount

    @pytest.mark.django_db
    def test_create_order_with_db(self, order_service):
        """需要数据库的测试"""
        from models import Order
        order = order_service.create_order(user_id=1, items=[])
        assert Order.objects.filter(id=order.id).exists()
```

### pytest 配置

```ini
# pytest.ini
[pytest]
DJANGO_SETTINGS_MODULE = myproject.settings
python_files = test_*.py
python_classes = Test*
python_functions = test_*
addopts = -v --tb=short
markers =
    django_db: 标记需要数据库的测试
    slow: 标记慢测试
```

---

## 命名规范

### 文件命名

| 测试框架 | 命名规则 | 示例 |
|---------|---------|------|
| unittest | `test_<模块名>.py` | `test_project_service.py` |
| pytest | `test_<模块名>.py` | `test_order_service.py` |

### 类命名

| 测试类型 | 命名规则 | 示例 |
|---------|---------|------|
| 单元测试 | `Test[被测类]UnitTest` | `TestOrderServiceUnitTest` |
| 集成测试 | `Test[被测类]` | `TestProjectService` |
| API测试 | `Test[资源]API` | `TestProjectAPI` |

### 方法命名

格式：`test_<方法名>_<场景描述>`

| ✅ 正确 | ❌ 错误 |
|--------|--------|
| `test_create_order_success` | `testCreateOrder` |
| `test_create_order_with_invalid_params` | `test_1` |
| `test_login_user_not_found` | |

---

## 编写检查点

### 测试结构要求

- 遵循 **AAA 模式**: Arrange (准备数据) → Act (执行方法) → Assert (验证结果)
- 使用 `setUp` / `setUpClass` 初始化测试数据
- 使用 `tearDown` / `tearDownClass` 清理测试数据
- 为复杂场景添加 docstring 说明测试意图

### 断言验证

| unittest | pytest |
|---------|--------|
| `self.assertEqual(actual, expected)` | `assert actual == expected` |
| `self.assertTrue(condition)` | `assert condition is True` |
| `self.assertIsNone(value)` | `assert value is None` |
| `self.assertIn(item, container)` | `assert item in container` |
| `self.assertRaises(ValueError, func, arg1, arg2)` | `with pytest.raises(ValueError): func(arg1, arg2)` |

### Mock 验证

```python
from unittest.mock import Mock, patch, call

# 验证方法被调用
mock_func.assert_called()
mock_func.assert_called_once()
mock_func.assert_called_with(arg1, arg2)
mock_func.assert_called_once_with(arg1, arg2)

# 验证调用次数
self.assertEqual(mock_func.call_count, 2)

# 验证调用序列
calls = [call(1), call(2)]
mock_func.assert_has_calls(calls)
```

### 集成测试数据管理

```python
class TestOrder(TestCase):

    @classmethod
    def setUpClass(cls):
        """类级别初始化，所有测试方法前执行一次"""
        super().setUpClass()
        cls.test_user = User.objects.create_user(username='test')

    def setUp(self):
        """方法级别初始化，每个测试方法前执行"""
        Order.objects.all().delete()

    def tearDown(self):
        """方法级别清理，每个测试方法后执行"""
        Order.objects.all().delete()

    @classmethod
    def tearDownClass(cls):
        """类级别清理，所有测试方法后执行一次"""
        User.objects.filter(username='test').delete()
        super().tearDownClass()
```

---

## AI 测试执行规则

### 自动化测试执行

- ✅ **必须**在编写完测试用例时，询问用户是否需要运行测试
- ✅ **必须**在工程根目录执行测试命令

| 框架 | 命令 |
|------|------|
| unittest | `cd [工程根目录] && python manage.py test [测试模块路径] -v 2` |
| pytest | `cd [工程根目录] && pytest [测试文件路径] -v` |

### unittest 示例

```bash
# 运行单个测试文件
cd /path/to/project && python manage.py test myapp.tests.test_project_service -v 2

# 运行单个测试类
cd /path/to/project && python manage.py test myapp.tests.test_project_service.TestProjectService -v 2

# 运行单个测试方法
cd /path/to/project && python manage.py test myapp.tests.test_project_service.TestProjectService.test_create_project -v 2
```

### pytest 示例

```bash
# 运行单个测试文件
cd /path/to/project && pytest myapp/tests/test_project_service.py -v

# 运行单个测试类
cd /path/to/project && pytest myapp/tests/test_project_service.py::TestProjectService -v

# 运行单个测试方法
cd /path/to/project && pytest myapp/tests/test_project_service.py::TestProjectService::test_create_project -v

# 运行带标记的测试
cd /path/to/project && pytest -m django_db -v
```

### 测试执行要点

- 需要切换到当前工程的根目录（包含 `manage.py` 的目录）
- 使用 `-v` 参数显示详细输出
- 测试失败时需要分析错误日志
- 如果测试报错，需要跟用户确认是否需要修复测试用例，并提供解决方案

---

## 附录：Mock 速查

### Mock 创建

```python
from unittest.mock import Mock, MagicMock, patch, PropertyMock

# 创建 Mock 对象
mock_obj = Mock()
mock_obj.method.return_value = 'result'
mock_obj.attribute = 'value'

# 创建带 spec 的 Mock（限制可用方法）
mock_client = Mock(spec=JenkinsClient)

# MagicMock（支持魔术方法）
mock_obj = MagicMock()
len(mock_obj)  # 不报错
```

### 设置返回值

```python
# 固定返回值
mock_func.return_value = 'result'
mock_func.return_value = {'key': 'value'}

# 多次调用返回不同值
mock_func.side_effect = ['first', 'second', 'third']

# 抛出异常
mock_func.side_effect = ValueError('error')

# 根据参数返回不同值
def mock_impl(arg):
    if arg == 'a':
        return 1
    return 2
mock_func.side_effect = mock_impl
```

### patch 使用

```python
# 装饰器方式
@patch('module.ClassName')
def test_method(self, MockClass):
    instance = MockClass.return_value
    instance.method.return_value = 'result'

# 上下文管理器
def test_method(self):
    with patch('module.function') as mock_func:
        mock_func.return_value = 'result'
        # 测试代码

# patch.object（替换对象属性）
@patch.object(JenkinsClient, 'build_job')
def test_method(self, mock_build):
    mock_build.return_value = 123

# patch 多个对象
@patch('module.ClassA')
@patch('module.ClassB')
def test_method(self, MockB, MockA):  # 注意顺序：从下往上
    pass
```

### 参数匹配

```python
from unittest.mock import ANY, call

# 任意参数
mock_func.assert_called_with(ANY, ANY)

# 验证调用序列
mock_func.assert_has_calls([call(1, 2), call(3, 4)])
```

---

## 工程特定测试场景

### Service 层测试

```python
from unittest import TestCase
from unittest.mock import Mock, patch
from jenkinsApp.services.jenkins_service import JenkinsClient


class JenkinsClientUnitTest(TestCase):
    """JenkinsClient 单元测试"""

    def setUp(self):
        self.mock_external_api = Mock()
        self.mock_external_api.api_id = 1
        self.mock_external_api.host = 'http://jenkins.example.com'
        self.mock_external_api.auth = '{"username": "test", "password": "test123"}'

    @patch('jenkinsApp.services.jenkins_service.ExternalApi.objects.filter')
    @patch('jenkins.Jenkins')
    def test_build_job_success(self, mock_jenkins_class, mock_filter):
        """测试触发 Jenkins 构建成功"""
        mock_filter.return_value.first.return_value = self.mock_external_api
        mock_server = Mock()
        mock_server.build_job.return_value = 12345
        mock_jenkins_class.return_value = mock_server

        client = JenkinsClient(api_id=1)
        queue_id = client.build_job('test-job', parameters={'branch': 'main'})

        self.assertEqual(queue_id, 12345)
        mock_server.build_job.assert_called_once_with('test-job', parameters={'branch': 'main'})

    @patch('jenkinsApp.services.jenkins_service.ExternalApi.objects.filter')
    def test_init_with_invalid_api_id(self, mock_filter):
        """测试无效的 API ID 初始化"""
        mock_filter.return_value.first.return_value = None

        with self.assertRaises(ValueError) as context:
            JenkinsClient(api_id=999)
        self.assertIn('No matching ExternalApi record found', str(context.exception))
```

### Celery 任务测试

```python
from django.test import TestCase
from unittest.mock import Mock, patch
from celery import current_app

from feishuApp.services.feishu_service import send_template_card_message


class FeishuTaskTest(TestCase):
    """飞书 Celery 任务测试"""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        current_app.conf.task_always_eager = True

    @patch('feishuApp.services.feishu_service.FeishuMessage')
    def test_send_template_card_message_success(self, mock_feishu_class):
        """测试发送模板卡片消息成功"""
        mock_feishu = Mock()
        mock_feishu.token = 'test_token'
        mock_feishu.api_base = 'https://open.feishu.cn'
        mock_feishu_class.return_value = mock_feishu

        with patch('requests.post') as mock_post:
            mock_post.return_value.status_code = 200
            mock_post.return_value.json.return_value = {'data': {'message_id': 'test_msg_id'}}

            result = send_template_card_message.apply(
                args=[],
                kwargs={
                    'feishu_api_id': 1,
                    'card_id': 'test_card',
                    'receive_id_type': 'open_id',
                    'receive_id': 'ou_test',
                    'template_variable': {'key': 'value'},
                    'tag': 'test'
                }
            )

            self.assertTrue(result.successful())
            self.assertEqual(result.result['message_id'], 'test_msg_id')

    @patch('feishuApp.services.feishu_service.FeishuMessage')
    def test_send_template_card_message_retry(self, mock_feishu_class):
        """测试任务失败时重试"""
        mock_feishu = Mock()
        mock_feishu.token = None
        mock_feishu_class.return_value = mock_feishu

        result = send_template_card_message.apply(
            args=[],
            kwargs={
                'feishu_api_id': 1,
                'card_id': 'test_card',
                'receive_id_type': 'open_id',
                'receive_id': 'ou_test',
                'template_variable': {},
                'tag': 'test'
            }
        )

        self.assertTrue(result.ready())
```

### 外部 API Client 测试

```python
from unittest import TestCase
from unittest.mock import Mock, patch

from feishuApp.services.feishu_service import FeishuMessage


class FeishuMessageUnitTest(TestCase):
    """飞书消息服务单元测试"""

    @patch('feishuApp.services.feishu_service.ExternalApi.objects.filter')
    @patch('requests.post')
    def test_get_access_token_success(self, mock_post, mock_filter):
        """测试获取飞书 access_token 成功"""
        mock_api = Mock()
        mock_api.host = 'https://open.feishu.cn'
        mock_api.auth = '{"app_id": "test_app", "app_secret": "test_secret"}'
        mock_filter.return_value.first.return_value = mock_api

        mock_post.return_value.status_code = 200
        mock_post.return_value.json.return_value = {'tenant_access_token': 'test_token_123', 'expire': 7200}

        feishu = FeishuMessage(api_id=1)

        self.assertEqual(feishu.token, 'test_token_123')
        mock_post.assert_called_once()

    @patch('feishuApp.services.feishu_service.ExternalApi.objects.filter')
    @patch('requests.post')
    def test_send_text_message(self, mock_post, mock_filter):
        """测试发送文本消息"""
        mock_api = Mock()
        mock_api.host = 'https://open.feishu.cn'
        mock_api.auth = '{"app_id": "test", "app_secret": "test"}'
        mock_filter.return_value.first.return_value = mock_api

        mock_post.return_value.status_code = 200
        mock_post.return_value.json.return_value = {'code': 0}

        feishu = FeishuMessage(api_id=1)
        result = feishu.send_text_message('ou_test_user', 'Hello World')

        self.assertEqual(result['code'], 0)
        call_args = mock_post.call_args
        self.assertIn('im/v1/messages', call_args[0][0])
```

### Django View 测试

```python
from django.test import TestCase, Client
from django.contrib.auth.models import User
from unittest.mock import Mock, patch

from releaseApp.models import Workflow, PublishRecord


class WorkflowViewTest(TestCase):
    """工单视图集成测试"""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.user = User.objects.create_user(username='testuser', password='testpass123', is_staff=True)

    def setUp(self):
        self.client = Client()
        self.client.login(username='testuser', password='testpass123')

    def tearDown(self):
        Workflow.objects.all().delete()
        PublishRecord.objects.all().delete()

    def test_create_workflow_success(self):
        """测试创建工单成功"""
        response = self.client.post(
            '/api/workflow/create/',
            data={
                'title': 'Test Workflow',
                'zone': 'test',
                'namespace': 'default',
                'service_list': [{'name': 'svc1', 'branch': 'main'}]
            },
            content_type='application/json'
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(Workflow.objects.count(), 1)
        workflow = Workflow.objects.first()
        self.assertEqual(workflow.title, 'Test Workflow')

    def test_list_workflows(self):
        """测试获取工单列表"""
        Workflow.objects.create(title='Workflow 1', zone='test', namespace='default', applicant=self.user)
        Workflow.objects.create(title='Workflow 2', zone='test', namespace='default', applicant=self.user)

        response = self.client.get('/api/workflow/list/')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()['data']), 2)

    def test_workflow_detail_permission(self):
        """测试工单详情权限控制"""
        other_user = User.objects.create_user(username='other', password='pass123')
        workflow = Workflow.objects.create(title='Private Workflow', zone='test', namespace='default', applicant=other_user)

        response = self.client.get(f'/api/workflow/{workflow.id}/')

        self.assertIn(response.status_code, [200, 403, 404])
```

### Channels WebSocket 测试

```python
from channels.testing import WebsocketCommunicator
from django.test import TestCase
from unittest.mock import Mock, patch

from CycloneSite.asgi import application


class WebSocketTest(TestCase):
    """WebSocket 连接测试"""

    async def test_websocket_connect(self):
        """测试 WebSocket 连接"""
        communicator = WebsocketCommunicator(application, '/ws/publish/record/')
        connected, subprotocol = await communicator.connect()

        self.assertTrue(connected)
        await communicator.disconnect()

    async def test_receive_build_update(self):
        """测试接收构建更新消息"""
        communicator = WebsocketCommunicator(application, '/ws/publish/record/')
        await communicator.connect()

        from channels.layers import get_channel_layer
        channel_layer = get_channel_layer()
        await channel_layer.group_send(
            'publish_record_group',
            {
                'type': 'send_build_update',
                'data': {'record_id': 1, 'type': 'status', 'building': True, 'result': 'running'}
            }
        )

        response = await communicator.receive_json_from()
        self.assertEqual(response['record_id'], 1)
        self.assertEqual(response['type'], 'status')

        await communicator.disconnect()
```

---

## 详细规范

**规范优先级**：项目定制 > 公共规范（冲突时以定制为准）

| 规范类型 | 项目定制（若存在） | 公共规范 |
|----------|----------|----------|
| Python测试 | [/doc/standard/Python测试规范.md](/doc/standard/Python测试规范.md) | [/wiki/standard/Python编码规范.md](/wiki/standard/Python编码规范.md) |