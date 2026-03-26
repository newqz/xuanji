# 玄机系统 API 参考文档

**版本**: v1.0.0  
**更新日期**: 2026-03-01  
**适用模块**: Shopify 主页优化

---

## 📋 目录

1. [主题管理 API](#主题管理-api)
2. [主页优化 API](#主页优化-api)
3. [资源管理 API](#资源管理-api)
4. [A/B测试 API](#ab测试-api)

---

## 主题管理 API

### 获取所有主题

```http
GET /v1/shopify/themes
```

**响应示例**:
```json
{
  "success": true,
  "message": "获取到 3 个主题",
  "data": {
    "main_theme": {
      "id": "12345",
      "name": "Dawn",
      "role": "MAIN"
    },
    "unpublished_themes": [...],
    "count": 3
  }
}
```

---

### 获取当前主题

```http
GET /v1/shopify/themes/main/current
```

**响应示例**:
```json
{
  "success": true,
  "data": {
    "id": "12345",
    "name": "Dawn",
    "role": "MAIN"
  }
}
```

---

### 获取主题文件列表

```http
GET /v1/shopify/themes/{theme_id}/files
```

**响应示例**:
```json
{
  "success": true,
  "data": {
    "all_files": [...],
    "by_type": {
      "templates": [...],
      "sections": [...],
      "assets": [...]
    },
    "count": 100
  }
}
```

---

### 获取文件内容

```http
GET /v1/shopify/themes/{theme_id}/files/content?filename=templates/index.json
```

**查询参数**:
- `filename`: 文件名

**响应示例**:
```json
{
  "success": true,
  "data": {
    "filename": "templates/index.json",
    "content": "{...}",
    "parsed": {...},
    "is_json": true
  }
}
```

---

### 更新主题文件

```http
POST /v1/shopify/themes/{theme_id}/files
```

**请求体**:
```json
{
  "files": [
    {
      "filename": "templates/index.json",
      "content": "{...}",
      "type": "TEXT"
    }
  ]
}
```

**响应示例**:
```json
{
  "success": true,
  "message": "成功更新 1 个文件",
  "data": {
    "updated_files": ["templates/index.json"],
    "count": 1
  }
}
```

---

### 发布主题

```http
POST /v1/shopify/themes/{theme_id}/publish
```

⚠️ **警告**: 会立即改变店铺外观

**响应示例**:
```json
{
  "success": true,
  "message": "主题已发布"
}
```

---

## 主页优化 API

### 分析主页

```http
GET /v1/shopify/homepage/analyze
```

**响应示例**:
```json
{
  "success": true,
  "score": 75,
  "stats": {
    "total_sections": 5,
    "hero_sections": 1,
    "product_sections": 2
  },
  "issues": ["缺少社交证明区块"],
  "suggestions": [...]
}
```

---

### 生成优化方案

```http
POST /v1/shopify/homepage/optimize
```

**请求体**:
```json
{
  "optimization_goal": "conversion",
  "style_preference": "modern"
}
```

**参数说明**:
- `optimization_goal`: `conversion` | `branding` | `engagement`
- `style_preference`: `minimal` | `modern` | `luxury` | `playful`

**响应示例**:
```json
{
  "success": true,
  "data": {
    "current_score": 75,
    "optimized_template": {...},
    "changes": ["添加 Hero Banner", "增加产品展示"]
  }
}
```

---

### 预览优化效果

```http
POST /v1/shopify/homepage/preview
```

**请求体**: 同 `/optimize`

**响应示例**:
```json
{
  "success": true,
  "data": {
    "comparison": {
      "current_sections": 5,
      "optimized_sections": 7
    },
    "preview_steps": [...]
  }
}
```

---

### SEO分析

```http
GET /v1/shopify/homepage/seo
```

**响应示例**:
```json
{
  "success": true,
  "recommendations": [
    {
      "field": "title",
      "suggested": "NEWQZ - 发现独特文创设计"
    }
  ],
  "checklist": [...]
}
```

---

### AI内容生成

```http
POST /v1/shopify/homepage/generate-content
```

**请求体**:
```json
{
  "section_type": "hero",
  "context": {
    "products": ["文创水杯"],
    "promotion": "春季新品"
  }
}
```

**参数说明**:
- `section_type`: `hero` | `product` | `testimonial`

**响应示例**:
```json
{
  "success": true,
  "data": {
    "variants": [
      {
        "title": "发现生活美学",
        "subtitle": "精选全球文创设计",
        "cta": "探索新品"
      }
    ]
  }
}
```

---

### 一键优化

```http
POST /v1/shopify/homepage/quick-optimize
```

⚠️ **警告**: 会立即更新线上主页

**响应示例**:
```json
{
  "success": true,
  "message": "主页优化已应用",
  "data": {
    "previous_score": 75,
    "changes": [...]
  }
}
```

---

## 资源管理 API

### 获取文件列表

```http
GET /v1/shopify/assets/files?limit=50&query=hero
```

**查询参数**:
- `limit`: 返回数量
- `query`: 搜索关键词

**响应示例**:
```json
{
  "success": true,
  "data": {
    "files": [...],
    "summary": {
      "total": 100,
      "images": 80,
      "videos": 20
    }
  }
}
```

---

### 从URL上传图片

```http
POST /v1/shopify/assets/upload-from-url
```

**请求体**:
```json
{
  "filename": "hero-banner.jpg",
  "image_url": "https://example.com/image.jpg"
}
```

**响应示例**:
```json
{
  "success": true,
  "data": {
    "filename": "assets/hero-banner.jpg",
    "url": "https://shop.com/cdn/shop/assets/hero-banner.jpg"
  }
}
```

---

### 更新Alt文本

```http
PUT /v1/shopify/assets/files/{file_id}/alt
```

**请求体**:
```json
{
  "alt_text": "精美文创产品展示"
}
```

**响应示例**:
```json
{
  "success": true,
  "message": "Alt文本已更新"
}
```

---

### 批量图片优化

```http
POST /v1/shopify/assets/optimize-all-images
```

**响应示例**:
```json
{
  "success": true,
  "data": {
    "missing_alt": 50,
    "suggestions": [...]
  }
}
```

---

## A/B测试 API

### 列出所有测试

```http
GET /v1/shopify/ab-tests
```

**响应示例**:
```json
{
  "success": true,
  "data": {
    "tests": [
      {
        "id": "abc123",
        "name": "Hero优化",
        "status": "running"
      }
    ]
  }
}
```

---

### 创建测试

```http
POST /v1/shopify/ab-tests
```

**请求体**:
```json
{
  "name": "主页Hero测试",
  "description": "测试不同Hero效果",
  "goal": "conversion",
  "variation_count": 2,
  "traffic_split": [50, 50]
}
```

**响应示例**:
```json
{
  "success": true,
  "data": {
    "test_id": "abc123",
    "setup_instructions": [...]
  }
}
```

---

### 开始测试

```http
POST /v1/shopify/ab-tests/{test_id}/start
```

**响应示例**:
```json
{
  "success": true,
  "message": "A/B测试已开始"
}
```

---

### 记录事件

```http
POST /v1/shopify/ab-tests/{test_id}/events
```

**请求体**:
```json
{
  "variation_id": "variant_0",
  "event_type": "conversion"
}
```

**事件类型**: `view` | `click` | `conversion`

**响应示例**:
```json
{
  "success": true,
  "message": "事件已记录"
}
```

---

### 获取结果

```http
GET /v1/shopify/ab-tests/{test_id}/results
```

**响应示例**:
```json
{
  "success": true,
  "results": [
    {
      "variation_id": "variant_0",
      "conversion_rate": 3.5
    },
    {
      "variation_id": "variant_1",
      "conversion_rate": 4.2
    }
  ],
  "winner": {
    "id": "variant_1",
    "conversion_rate": 4.2
  }
}
```

---

### 应用获胜变体

```http
POST /v1/shopify/ab-tests/{test_id}/apply-winner
```

**响应示例**:
```json
{
  "success": true,
  "message": "已应用获胜变体: 版本B",
  "data": {
    "instructions": [...]
  }
}
```

---

## 错误处理

### 标准错误格式

```json
{
  "success": false,
  "message": "错误描述",
  "data": {
    "errors": [...]
  }
}
```

### HTTP状态码

| 状态码 | 含义 |
|--------|------|
| 200 | 成功 |
| 404 | 资源不存在 |
| 422 | 请求参数错误 |
| 500 | 服务器错误 |

---

## 速率限制

- 标准API: 每秒50请求
- Bulk Operations: 每分钟1个
- 超过限制会返回 429 状态码

---

## 相关文档

- [项目概览](./PROJECT_HOMEOPT.md)
- [更新日志](./CHANGELOG_v1.0.0.md)
- [Shopify API文档](https://shopify.dev/docs/api/admin-graphql/latest)

---

**版本**: v1.0.0  
**更新时间**: 2026-03-01
