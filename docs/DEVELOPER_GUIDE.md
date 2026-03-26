# 玄机系统开发者协作指南
## 版本: v0.3.1
## 最后更新: 2026-03-03

---

## 👥 团队角色

### 后端开发者
- **职责**: API开发、适配器维护、性能优化
- **重点文档**: [API参考](API_REFERENCE.md), [架构设计](ARCHITECTURE.md)
- **核心代码**: `adapters/`, `api/`, `models/`

### DevOps工程师
- **职责**: 部署、监控、日志管理
- **重点文档**: [部署指南](DEPLOY_PRODUCTION.md), Docker配置
- **核心文件**: `docker-compose.yml`, `deploy-production.sh`

### 产品经理/业务
- **职责**: 需求分析、功能验收
- **重点文档**: [使用说明书](USER_MANUAL.md), [Phase 2报告](PHASE2_REPORT.md)

---

## 🗂️ 代码结构

```
xuanji/
├── adapters/              # 平台适配器
│   ├── amazon/           # Amazon SP-API
│   │   ├── sp_api.py     # 核心适配器 ⭐
│   │   ├── rate_limiter.py # 限流管理器
│   │   └── ...
│   ├── shopify/          # Shopify GraphQL
│   └── tiktok/           # TikTok Shop (预留)
├── api/                   # RESTful API
│   ├── main.py           # FastAPI入口
│   └── v1/               # API版本1
│       ├── amazon.py
│       ├── shopify.py
│       └── ...
├── models/               # 数据模型
│   └── schemas.py
├── config/               # 配置管理
│   └── settings.py
├── docs/                 # 文档
│   ├── SELF_AUTHORIZATION.md  # Amazon配置
│   └── ...
├── tests/                # 测试
└── memory/               # 开发日志
```

---

## 🔧 开发规范

### 代码风格
- 遵循 PEP 8
- 使用类型注解 (Python 3.6+ compatible)
- 函数文档字符串使用 Google Style

```python
async def get_orders(
    self,
    created_after: Optional[datetime] = None,
    max_results: int = 100,
) -> List[Order]:
    """获取订单列表
    
    Args:
        created_after: 起始时间
        max_results: 最大返回数量 (1-100)
        
    Returns:
        订单列表
        
    Raises:
        HTTPStatusError: API请求失败
    """
```

### 错误处理
所有 API 调用必须使用 `_make_request()` 方法：

```python
# ✅ 正确
response = await self._make_request(
    "GET",
    f"{self.base_url}/orders/v0/orders",
    params=params
)

# ❌ 错误 (旧方式)
async with httpx.AsyncClient() as client:
    response = await client.get(...)
    response.raise_for_status()
```

### 限流管理
系统会自动处理限流，但开发者可以查询限流状态：

```python
# 查询限流信息
limit = client.rate_limiter.get_limit("orders")
remaining = client.rate_limiter.get_remaining("orders")
```

---

## 📝 开发流程

### 1. 功能开发

```bash
# 1. 创建分支
git checkout -b feature/your-feature

# 2. 开发代码
# ... 编写代码 ...

# 3. 本地测试
python3 -m pytest tests/

# 4. 提交代码
git add .
git commit -m "feat: 描述你的功能"

# 5. 合并到主分支
git checkout main
git merge feature/your-feature
```

### 2. 适配器开发

开发新的 Amazon API 适配器步骤：

1. **查阅文档**: 阅读 Amazon SP-API 官方文档
2. **实现方法**: 在 `sp_api.py` 中添加新方法
3. **使用 `_make_request`**: 确保使用统一请求方法
4. **添加测试**: 在 `tests/` 添加单元测试
5. **更新文档**: 更新 [API参考](API_REFERENCE.md)

示例：

```python
async def new_api_method(self, param: str) -> Dict[str, Any]:
    """新API方法说明"""
    response = await self._make_request(
        "GET",
        f"{self.base_url}/new/endpoint",
        params={"param": param}
    )
    return response.json()
```

---

## 🔍 调试技巧

### 查看日志

```python
import logging

# 开启调试日志
logging.basicConfig(level=logging.DEBUG)

# 使用
logger = logging.getLogger("sp_api")
logger.debug("调试信息")
```

### 测试单个API

```python
import asyncio
from adapters.amazon.sp_api import AmazonSPAPI

async def test():
    client = AmazonSPAPI(use_sandbox=True)
    
    # 测试订单API
    orders = await client.get_orders(max_results=1)
    print(f"获取到 {len(orders)} 个订单")
    
    # 测试库存API
    inventory = await client.get_inventory()
    print(f"获取到 {len(inventory)} 个库存项")

asyncio.run(test())
```

### 限流调试

```python
# 查看当前限流状态
print(f"Orders API 限流: {client.rate_limiter.get_limit('orders')}")
print(f"剩余请求数: {client.rate_limiter.get_remaining('orders')}")
```

---

## 🚨 故障排查

### 常见问题

#### Q1: 429 Too Many Requests
**原因**: 请求频率过高  
**解决**: 系统已自动处理，无需手动干预

#### Q2: 401 Unauthorized
**原因**: Token过期或无效  
**解决**: 检查 `AMAZON_REFRESH_TOKEN` 是否有效，重新授权

#### Q3: ImportError
**原因**: 缺少依赖  
**解决**: `pip3 install -r requirements.txt`

---

## 📞 协作沟通

### 代码审查清单
- [ ] 是否使用了 `_make_request()` 方法？
- [ ] 是否有适当的错误处理？
- [ ] 是否添加了类型注解？
- [ ] 是否有文档字符串？
- [ ] 是否更新了相关文档？

### 提交信息规范
```
feat: 新功能
doc: 文档更新
fix: 修复bug
refactor: 重构代码
test: 添加测试
```

---

## 📚 学习资源

- [Amazon SP-API 官方文档](https://developer-docs.amazon.com/sp-api/)
- [FastAPI 文档](https://fastapi.tiangolo.com/)
- [Python asyncio 指南](https://docs.python.org/3/library/asyncio.html)

---

*最后更新: 2026-03-03*
*维护者: 千影 (Qianying)*
