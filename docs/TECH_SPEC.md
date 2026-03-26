# 玄机系统 技术规范

**版本**: v0.2.0  
**日期**: 2026-02-28  
**适用范围**: 所有协作开发者

---

## 📋 目录

1. [代码规范](#代码规范)
2. [架构设计](#架构设计)
3. [API设计规范](#api设计规范)
4. [数据模型规范](#数据模型规范)
5. [错误处理规范](#错误处理规范)
6. [测试规范](#测试规范)
7. [Git提交规范](#git提交规范)

---

## 代码规范

### Python代码风格

遵循 **PEP 8** 规范，使用 **Black** 格式化

```bash
# 安装格式化工具
pip install black isort

# 格式化代码
black .
isort .
```

### 命名规范

| 类型 | 规范 | 示例 |
|-----|------|------|
| 模块/包 | 小写，下划线分隔 | `shopify_client.py` |
| 类 | 大驼峰 | `ShopifyGraphQLClient` |
| 函数/方法 | 小写，下划线分隔 | `get_products()` |
| 常量 | 大写，下划线分隔 | `API_VERSION = "2024-10"` |
| 私有变量 | 下划线前缀 | `_access_token` |

### 文档字符串

使用 **Google Style** 文档字符串

```python
def get_products(self, first: int = 10) -> List[Dict[str, Any]]:
    """
    获取产品列表
    
    Args:
        first: 返回数量，默认10，最大50
    
    Returns:
        产品列表，每个产品为字典格式
    
    Raises:
        HTTPException: API请求失败时抛出
    
    Example:
        >>> products = await client.get_products(first=5)
        >>> print(products[0]["title"])
    """
```

---

## 架构设计

### 系统架构

```
┌─────────────────────────────────────────────────────────────┐
│                        飞书 / 用户界面                         │
└─────────────────────────┬───────────────────────────────────┘
                          │
        ┌─────────────────┴─────────────────┐
        ▼                                   ▼
┌─────────────────────┐                   ┌──────────────────────┐
│    🎋 灵犀AI系统     │◄─── API ────────►│      玄机系统         │
│  (智能编排层)        │   策略/指令       │   (数据中枢层)        │
│                     │                   │                      │
│ • Genesis AI        │   数据/洞察       │ • Shopify GraphQL    │
│ • Marketplace AI    │◄────────────────►│ • Amazon SP-API      │
│ • Nexus AI          │                   │ • TikTok Shop (未来)  │
└─────────────────────┘                   └──────────────────────┘
```

### 目录结构

```
xuanji/
├── adapters/              # 平台适配器层
│   ├── amazon/           # Amazon SP-API适配
│   └── shopify/          # Shopify GraphQL适配
│       ├── graphql_client.py   # GraphQL客户端
│       └── admin_api.py        # REST客户端(废弃)
├── api/                   # API层
│   ├── main.py           # FastAPI主入口
│   └── v1/               # API版本1
│       ├── amazon.py     # Amazon路由
│       └── shopify_graphql.py  # Shopify路由
├── config/               # 配置层
│   ├── settings.py       # 配置管理
│   └── .env             # 环境变量
├── core/                 # 核心业务逻辑
├── models/               # 数据模型层
│   └── schemas.py        # Pydantic模型
├── utils/                # 工具函数
├── docs/                 # 文档
│   ├── API_DOCUMENTATION.md
│   ├── DEVELOPMENT_LOG.md
│   ├── TECH_SPEC.md
│   └── DEPLOYMENT.md
└── tests/                # 测试
```

### 分层原则

1. **适配器层 (Adapters)**: 处理与外部平台的通信
   - 封装平台特定API
   - 处理认证和错误
   - 数据转换

2. **API层**: 暴露HTTP接口
   - 路由定义
   - 请求验证
   - 响应格式化

3. **模型层**: 数据定义
   - Pydantic模型
   - 类型注解
   - 序列化/反序列化

---

## API设计规范

### URL设计

```
/v{版本}/{平台}/{资源}/{动作}

示例:
/v1/shopify/products              # 获取产品列表
/v1/shopify/products/{id}         # 获取单个产品
/v1/shopify/products/{id}/update  # 更新产品
```

### HTTP方法

| 方法 | 用途 | 幂等性 |
|-----|------|-------|
| GET | 获取资源 | ✅ |
| POST | 创建资源 | ❌ |
| PUT | 更新资源（完整） | ✅ |
| PATCH | 更新资源（部分） | ❌ |
| DELETE | 删除资源 | ✅ |

### 响应格式

**成功响应**:
```json
{
  "success": true,
  "message": "操作成功描述",
  "data": { ... },
  "timestamp": "2026-02-28T10:00:00"
}
```

**分页响应**:
```json
{
  "success": true,
  "data": [ ... ],
  "total": 100,
  "page": 1,
  "page_size": 20,
  "has_more": true
}
```

**错误响应**:
```json
{
  "success": false,
  "message": "错误描述",
  "error_code": "ERROR_CODE",
  "timestamp": "2026-02-28T10:00:00"
}
```

### 状态码使用

| 状态码 | 使用场景 |
|-------|---------|
| 200 | 成功 |
| 201 | 创建成功 |
| 400 | 请求参数错误 |
| 401 | 未认证 |
| 403 | 无权限 |
| 404 | 资源不存在 |
| 422 | 业务逻辑错误 |
| 429 | 限流 |
| 500 | 服务器内部错误 |

---

## 数据模型规范

### Pydantic模型

```python
from pydantic import BaseModel, Field
from typing import Optional

class ProductCreate(BaseModel):
    """创建产品请求模型"""
    title: str = Field(..., min_length=1, max_length=255, description="产品标题")
    description: Optional[str] = Field(None, max_length=5000, description="产品描述")
    price: float = Field(..., gt=0, description="产品价格")
    
    class Config:
        json_schema_extra = {
            "example": {
                "title": "示例产品",
                "description": "产品描述",
                "price": 99.99
            }
        }
```

### 字段命名

- 使用小写+下划线（snake_case）
- 避免缩写
- 布尔字段使用`is_`或`has_`前缀

```python
# ✅ 正确
is_active: bool
created_at: datetime
product_type: str

# ❌ 错误
isActive: bool      #  camelCase
createdAt: datetime #  camelCase
prod_type: str      #  缩写
```

---

## 错误处理规范

### 异常分类

```python
class XuanjiException(Exception):
    """基础异常类"""
    pass

class PlatformAPIException(XuanjiException):
    """平台API异常"""
    def __init__(self, message, platform, status_code=None):
        super().__init__(message)
        self.platform = platform
        self.status_code = status_code

class AuthenticationException(XuanjiException):
    """认证异常"""
    pass

class ValidationException(XuanjiException):
    """数据验证异常"""
    pass
```

### 错误日志

```python
import logging

logger = logging.getLogger(__name__)

try:
    result = await api_client.get_products()
except Exception as e:
    logger.error(f"获取产品失败: {str(e)}", exc_info=True)
    raise HTTPException(status_code=500, detail="获取产品失败")
```

---

## 测试规范

### 测试结构

```
tests/
├── __init__.py
├── conftest.py          # 测试配置和fixtures
├── test_adapters/       # 适配器测试
│   ├── test_amazon.py
│   └── test_shopify.py
├── test_api/           # API测试
│   └── test_routes.py
└── test_models/        # 模型测试
    └── test_schemas.py
```

### 测试命名

```python
# 测试函数命名
def test_get_products_success():
    """测试获取产品成功"""
    pass

def test_get_products_not_found():
    """测试产品不存在"""
    pass

def test_create_product_validation_error():
    """测试创建产品验证错误"""
    pass
```

### 测试示例

```python
import pytest
from httpx import AsyncClient

@pytest.mark.asyncio
async def test_get_products(client: AsyncClient):
    """测试获取产品列表"""
    response = await client.get("/v1/shopify/products?limit=5")
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["success"] is True
    assert "data" in data
    assert len(data["data"]) <= 5
```

---

## Git提交规范

### 提交消息格式

```
<type>(<scope>): <subject>

<body>

<footer>
```

### Type说明

| 类型 | 说明 |
|-----|------|
| feat | 新功能 |
| fix | Bug修复 |
| docs | 文档更新 |
| style | 代码格式（不影响功能）|
| refactor | 重构 |
| test | 测试相关 |
| chore | 构建/工具相关 |

### 示例

```bash
feat(shopify): 添加GraphQL页面管理接口

- 实现Pages查询和修改
- 支持创建品牌故事页面
- 添加错误处理

Closes #123
```

```bash
fix(amazon): 修复订单日期解析错误

datetime.fromisoformat()在Python 3.6下不兼容
改用dateutil.parser
```

---

## 环境配置

### 开发环境

```bash
# 创建虚拟环境
python3.11 -m venv venv
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt
pip install -r requirements-dev.txt  # 开发依赖

# 配置环境变量
cp config/.env.example config/.env
# 编辑 .env 填入凭证

# 启动开发服务器
python -m uvicorn api.main:app --reload
```

### 代码检查

```bash
# 格式化
black .
isort .

# 类型检查
mypy .

# 代码风格检查
flake8 .

# 测试
pytest
```

---

## 安全规范

### 敏感信息处理

- API密钥存储在环境变量
- 不在代码中硬编码凭证
- 日志中不打印敏感信息

```python
# ✅ 正确
from config.settings import settings
api_key = settings.SHOPIFY_ACCESS_TOKEN

# ❌ 错误
api_key = "shpat_xxx"  # 硬编码
```

### 权限最小化原则

- 仅申请必要的API权限
- 定期轮换API密钥
- 监控异常访问

---

## 性能优化

### 异步编程

所有IO操作使用`async/await`

```python
# ✅ 正确
async def get_products(self):
    async with httpx.AsyncClient() as client:
        response = await client.get(url)
        return response.json()

# ❌ 错误
def get_products(self):  # 同步阻塞
    response = requests.get(url)
    return response.json()
```

### 缓存策略

```python
from functools import lru_cache

@lru_cache(maxsize=100)
def get_cached_product(product_id: str):
    return db.query(Product).get(product_id)
```

---

**最后更新**: 2026-02-28 by 千影
