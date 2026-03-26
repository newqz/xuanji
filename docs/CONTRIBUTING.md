# 玄机系统 贡献指南

**版本**: v0.2.0  
**日期**: 2026-02-28  
**欢迎**: 所有开发者

---

## 🎯 欢迎贡献

感谢您对玄机系统的关注！我们欢迎各种形式的贡献：

- 🐛 报告Bug
- 💡 提出新功能建议
- 📝 改进文档
- 🔧 提交代码修复
- ✨ 添加新功能

---

## 📋 目录

1. [开发环境搭建](#开发环境搭建)
2. [代码贡献流程](#代码贡献流程)
3. [代码规范](#代码规范)
4. [提交规范](#提交规范)
5. [测试要求](#测试要求)
6. [文档要求](#文档要求)
7. [审查流程](#审查流程)

---

## 开发环境搭建

### 1. Fork项目

```bash
# 在GitHub上Fork项目到你的账号
# 然后克隆你的Fork

git clone https://github.com/[your-username]/xuanji.git
cd xuanji
```

### 2. 添加上游仓库

```bash
# 添加原始仓库作为上游
git remote add upstream https://github.com/original/xuanji.git

# 验证
git remote -v
```

### 3. 创建虚拟环境

```bash
python3.11 -m venv venv
source venv/bin/activate  # Linux/Mac
# 或 venv\Scripts\activate  # Windows

pip install --upgrade pip
pip install -r requirements.txt
pip install -r requirements-dev.txt
```

### 4. 配置环境变量

```bash
cp config/.env.example config/.env
# 编辑config/.env填入你的测试凭证
```

### 5. 运行测试

```bash
pytest
```

---

## 代码贡献流程

### 1. 创建分支

```bash
# 确保在主分支上
git checkout main
git pull upstream main

# 创建功能分支
git checkout -b feature/你的功能名称
# 或
git checkout -b fix/bug描述
```

**分支命名规范**:
- `feature/` - 新功能
- `fix/` - Bug修复
- `docs/` - 文档更新
- `refactor/` - 代码重构
- `test/` - 测试相关

### 2. 开发代码

```bash
# 开发你的功能
# ...

# 运行测试确保没有破坏现有功能
pytest

# 检查代码风格
black .
isort .
flake8 .
```

### 3. 提交代码

```bash
# 添加修改的文件
git add .

# 提交（遵循提交规范）
git commit -m "feat(shopify): 添加页面删除功能

- 实现DELETE /v1/shopify/pages/{id}
- 添加错误处理
- 添加单元测试

Closes #123"

# 推送到你的Fork
git push origin feature/你的功能名称
```

### 4. 创建Pull Request

1. 访问你的Fork页面
2. 点击 "New Pull Request"
3. 填写PR描述（参考模板）
4. 等待代码审查

---

## 代码规范

### Python代码风格

我们使用 **Black** 和 **isort** 格式化代码：

```bash
# 格式化
black .
isort .

# 检查
black --check .
isort --check-only .
```

### 类型注解

所有函数必须添加类型注解：

```python
# ✅ 正确
async def get_products(self, first: int = 10) -> List[Dict[str, Any]]:
    pass

# ❌ 错误
async def get_products(self, first=10):
    pass
```

### 文档字符串

使用Google Style文档字符串：

```python
def create_product(self, title: str, description: str = "") -> Dict[str, Any]:
    """
    创建新产品
    
    Args:
        title: 产品标题，必填
        description: 产品描述，可选
    
    Returns:
        创建的产品信息字典
    
    Raises:
        HTTPException: API请求失败
    
    Example:
        >>> product = await client.create_product(
        ...     title="新产品",
        ...     description="产品描述"
        ... )
    """
```

---

## 提交规范

### 提交消息格式

```
<type>(<scope>): <subject>

<body>

<footer>
```

### Type说明

| 类型 | 说明 | 示例 |
|-----|------|------|
| feat | 新功能 | `feat(shopify): 添加页面管理` |
| fix | Bug修复 | `fix(amazon): 修复订单解析错误` |
| docs | 文档更新 | `docs(api): 更新接口文档` |
| style | 代码格式 | `style: 格式化代码` |
| refactor | 重构 | `refactor(shopify): 重构GraphQL客户端` |
| test | 测试 | `test: 添加单元测试` |
| chore | 工具/构建 | `chore: 更新依赖` |

### Scope说明

- `shopify` - Shopify相关
- `amazon` - Amazon相关
- `api` - API接口
- `docs` - 文档
- `config` - 配置
- `deps` - 依赖

### 提交示例

```bash
# 简单提交
git commit -m "feat(shopify): 添加页面删除接口"

# 详细提交
git commit -m "feat(shopify): 添加Pages删除功能

- 实现DELETE /v1/shopify/pages/{id}
- 添加权限检查
- 添加错误处理
- 添加单元测试

Closes #123"
```

---

## 测试要求

### 测试覆盖率

- 新代码测试覆盖率必须 >= 80%
- 关键路径必须100%覆盖

### 测试文件位置

```
tests/
├── test_adapters/
│   ├── test_shopify.py
│   └── test_amazon.py
├── test_api/
│   └── test_routes.py
└── test_models/
    └── test_schemas.py
```

### 测试示例

```python
import pytest
from httpx import AsyncClient

@pytest.mark.asyncio
async def test_create_product(client: AsyncClient):
    """测试创建产品"""
    # 准备数据
    product_data = {
        "title": "测试产品",
        "description": "测试描述"
    }
    
    # 执行请求
    response = await client.post(
        "/v1/shopify/products",
        json=product_data
    )
    
    # 验证结果
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["data"]["title"] == "测试产品"
```

### 运行测试

```bash
# 运行所有测试
pytest

# 运行特定测试
pytest tests/test_adapters/test_shopify.py

# 生成覆盖率报告
pytest --cov=xuanji --cov-report=html
```

---

## 文档要求

### 必须更新的文档

- [ ] API接口变更 → 更新 `docs/API_DOCUMENTATION.md`
- [ ] 新功能添加 → 更新 `docs/DEVELOPMENT_LOG.md`
- [ ] 架构变更 → 更新 `docs/TECH_SPEC.md`
- [ ] 部署变更 → 更新 `docs/DEPLOYMENT.md`

### 代码注释

```python
# ✅ 好的注释 - 解释为什么
# 使用指数退避避免触发Shopify速率限制
@retry(wait=wait_exponential(multiplier=1, min=4, max=10))

# ❌ 不好的注释 - 重复代码
# 获取产品列表
async def get_products():  # 这行是废话
```

---

## 审查流程

### 审查标准

- [ ] 代码符合风格规范
- [ ] 测试覆盖率达标
- [ ] 文档已更新
- [ ] 没有安全漏洞
- [ ] 性能影响评估

### 审查者检查清单

```markdown
## 审查检查清单

- [ ] 代码逻辑正确
- [ ] 测试充分
- [ ] 文档完整
- [ ] 风格一致
- [ ] 无安全隐患
- [ ] 性能可接受

## 建议

- 
```

---

## 新功能提案

### 提案流程

1. **创建Issue**
   ```markdown
   ## 功能描述
   
   清晰描述你想要的功能
   
   ## 使用场景
   
   描述这个功能的使用场景
   
   ## 预期行为
   
   描述功能应该如何工作
   
   ## 可能的实现方案
   
   如果你有想法，可以描述
   ```

2. **讨论确认**
   - 等待维护者反馈
   - 讨论技术方案
   - 确认实现方式

3. **开始开发**
   - 创建分支
   - 实现功能
   - 提交PR

---

## Bug报告

### 报告模板

```markdown
## Bug描述

简洁描述Bug

## 复现步骤

1. 步骤一
2. 步骤二
3. 步骤三

## 预期行为

描述应该发生什么

## 实际行为

描述实际发生了什么

## 环境信息

- 操作系统: 
- Python版本: 
- 玄机版本: 

## 日志/错误信息

```
粘贴错误日志
```

## 其他信息

其他有帮助的信息
```

---

## 社区行为准则

### 我们的承诺

- 友好和耐心
- 欢迎新成员
- 尊重不同观点
- 接受建设性批评

### 不可接受的行为

- 侮辱性评论
- 人身攻击
- 骚扰行为
- 歧视性言论

---

## 联系维护者

- **项目负责人**: 领航员
- **技术维护**: 千影 (Qianying)
- **讨论区**: [GitHub Discussions]

---

## 感谢

感谢所有为玄机系统做出贡献的开发者！

---

**最后更新**: 2026-02-28 by 千影
