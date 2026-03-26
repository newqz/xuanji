# 玄机系统 API 使用文档

**版本**: v0.2.0 (GraphQL)  
**日期**: 2026-02-28  
**文档状态**: 持续更新

---

## 📚 目录

1. [快速开始](#快速开始)
2. [API 认证](#api-认证)
3. [Shopify API](#shopify-api)
4. [Amazon API](#amazon-api)
5. [错误处理](#错误处理)
6. [速率限制](#速率限制)

---

## 快速开始

### 1. 启动服务

```bash
cd /root/.openclaw/workspace/xuanji
./start.sh dev
```

### 2. 验证服务

```bash
curl http://localhost:8000/health
```

### 3. 查看文档

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

---

## API 认证

### 当前版本

**注意**: 当前版本为内部使用，暂未实现OAuth认证。所有API开放访问。

### 后续版本

将添加以下认证方式：
- API Key认证
- JWT Token认证
- OAuth 2.0 (如需对外开放)

---

## Shopify API

基于 **Shopify GraphQL Admin API 2024-10**

> ⚠️ **重要**: Shopify REST API 已于 2024-10-01 标记为 Legacy，2025-02-01 后停止支持

### 店铺信息

#### 获取店铺信息
```http
GET /v1/shopify/store/info
```

**响应示例**:
```json
{
  "success": true,
  "data": {
    "platform": "shopify",
    "shop_id": "2088992823",
    "name": "NEWQZ",
    "domain": "newqz.com",
    "currency": "USD",
    "timezone": "Asia/Shanghai"
  }
}
```

### 产品管理

#### 获取产品列表
```http
GET /v1/shopify/products?limit=10
```

**参数**:
- `limit`: 返回数量 (1-50)，默认10

**响应示例**:
```json
{
  "success": true,
  "message": "获取到 5 个产品",
  "data": [
    {
      "id": "5399865295001",
      "title": "3D Falling Sand Art...",
      "price": "45.99",
      "inventory_quantity": 100
    }
  ]
}
```

#### 创建产品
```http
POST /v1/shopify/products
Content-Type: application/json

{
  "title": "AI生成的商品标题",
  "description": "<p>商品描述...</p>",
  "vendor": "NEWQZ",
  "product_type": "家居装饰",
  "tags": ["AI生成", "文创"]
}
```

#### 更新产品
```http
PUT /v1/shopify/products/{product_id}
Content-Type: application/json

{
  "title": "优化后的标题",
  "description": "<p>优化后的描述...</p>",
  "tags": ["AI优化", "热销"]
}
```

#### 删除产品
```http
DELETE /v1/shopify/products/{product_id}
```

### 订单管理

#### 获取订单列表
```http
GET /v1/shopify/orders?limit=10
```

**响应示例**:
```json
{
  "success": true,
  "message": "获取到 5 个订单",
  "data": [
    {
      "order_id": "5595143569561",
      "total": 135.99,
      "currency": "USD",
      "status": "pending"
    }
  ]
}
```

### 内容管理 (新增功能)

#### 创建页面
```http
POST /v1/shopify/pages
Content-Type: application/json

{
  "title": "品牌故事",
  "body": "<h1>我们的故事</h1><p>...</p>",
  "handle": "brand-story"
}
```

**用途**: 灵犀AI生成品牌故事、营销页面

#### 获取页面列表
```http
GET /v1/shopify/pages?limit=10
```

#### 更新页面
```http
PUT /v1/shopify/pages/{page_id}
Content-Type: application/json

{
  "title": "更新后的标题",
  "body": "<p>更新后的内容...</p>"
}
```

### 博客管理

#### 获取博客列表
```http
GET /v1/shopify/blogs
```

#### 创建文章
```http
POST /v1/shopify/articles
Content-Type: application/json

{
  "blog_id": "12345678",
  "title": "2024年文创趋势分析",
  "content": "<p>AI生成的分析文章...</p>",
  "author": "AI Assistant"
}
```

**用途**: 灵犀AI自动生成SEO博客内容

### 库存管理

#### 更新库存
```http
POST /v1/shopify/inventory/update
Content-Type: application/json

{
  "inventory_item_id": "1234567890",
  "location_id": "9876543210",
  "available": 100
}
```

---

## Amazon API

基于 **Amazon SP-API**

> ⚠️ **注意**: 需要完成Seller Central授权获取Refresh Token

### 店铺信息

```http
GET /v1/amazon/store/info
```

### 订单管理

#### 获取订单列表
```http
GET /v1/amazon/orders?days=7&limit=50
```

**参数**:
- `days`: 查询最近几天的订单 (1-30)，默认7
- `status`: 订单状态过滤 (Pending/Shipped/Delivered/Cancelled)
- `limit`: 返回数量 (1-100)，默认50

### 库存管理

```http
GET /v1/amazon/inventory
```

---

## 错误处理

### 错误响应格式

```json
{
  "success": false,
  "message": "错误描述",
  "timestamp": "2026-02-28T10:00:00"
}
```

### 常见错误码

| HTTP状态码 | 含义 | 解决方案 |
|-----------|------|---------|
| 400 | 请求参数错误 | 检查请求参数格式 |
| 401 | 认证失败 | 检查API凭证配置 |
| 404 | 资源不存在 | 检查ID是否正确 |
| 422 | 业务逻辑错误 | 检查数据合法性 |
| 429 | 请求过于频繁 | 降低请求频率 |
| 500 | 服务器内部错误 | 查看日志排查 |

---

## 速率限制

### Shopify

- GraphQL API: 每秒2个请求
- 批量操作建议使用Bulk Operations

### Amazon

- 根据具体API端点不同
- 默认: 1秒/请求
- 建议实现指数退避重试

---

## SDK示例

### Python

```python
import requests

BASE_URL = "http://localhost:8000"

# 获取Shopify产品列表
response = requests.get(f"{BASE_URL}/v1/shopify/products?limit=10")
products = response.json()

# 创建产品
new_product = {
    "title": "AI生成的标题",
    "description": "<p>AI生成的描述</p>",
    "vendor": "NEWQZ",
    "tags": ["AI生成"]
}
response = requests.post(f"{BASE_URL}/v1/shopify/products", json=new_product)
```

### cURL

```bash
# 获取订单
curl http://localhost:8000/v1/shopify/orders?limit=5

# 创建页面
curl -X POST http://localhost:8000/v1/shopify/pages \
  -H "Content-Type: application/json" \
  -d '{
    "title": "品牌故事",
    "body": "<p>我们的故事...</p>"
  }'
```

---

## 相关文档

- [开发日志](./DEVELOPMENT_LOG.md)
- [技术规范](./TECH_SPEC.md)
- [部署指南](./DEPLOYMENT.md)
- [故障排查](./TROUBLESHOOTING.md)

---

**最后更新**: 2026-02-28 by 千影
