# 玄机系统 Amazon API 开发总结

**开发日期**: 2026-03-01  
**版本**: v0.3.0  
**状态**: 🚧 沙盒环境开发中

---

## 📋 开发完成情况

### ✅ 已完成的模块

#### 1. SP-API 核心适配器 (`adapters/amazon/sp_api.py`)
| API | 状态 | 说明 |
|-----|------|------|
| Orders API | ✅ 已开发 | 订单查询、详情获取 |
| FBA Inventory API | ✅ 已开发 | FBA库存查询 |
| Catalog Items API | ✅ 已开发 | 产品目录搜索、详情 |
| Pricing API | ✅ 已开发 | 竞争价格、报价查询 |
| Reports API | ✅ 已开发 | 报告创建、下载 |
| Listings Items API | ✅ 已开发 | Listing CRUD |
| A+ Content API | ✅ 已开发 | A+内容管理 |
| Feeds API | ✅ 已开发 | 批量Feed上传 |
| Notifications API | ✅ 已开发 | 通知订阅 |
| Product Fees API | ✅ 已开发 | 费用估算 |

#### 2. Advertising API 适配器 (`adapters/amazon/ads_api.py`)
| API | 状态 | 说明 |
|-----|------|------|
| Profiles API | ✅ 已开发 | 广告账户管理 |
| Sponsored Products | ✅ 已开发 | SP广告活动、广告组、关键词 |
| Sponsored Brands | ✅ 已开发 | SB广告活动管理 |
| Reports API | ✅ 已开发 | 广告报告 |

#### 3. 数据模型 (`models/schemas.py`)
- ✅ Order, OrderItem, OrderStatus
- ✅ Inventory
- ✅ CatalogItem
- ✅ APlusContentDocument, APlusContentModule
- ✅ Report, Feed
- ✅ CompetitivePrice
- ✅ ListingItem

#### 4. API 路由
| 路由模块 | 路径 | 功能 |
|----------|------|------|
| amazon_core.py | /v1/amazon/* | 订单、库存、店铺信息 |
| amazon_catalog.py | /v1/amazon/catalog/* | 产品目录 |
| amazon_aplus.py | /v1/amazon/aplus/* | A+内容管理 |
| amazon_reports.py | /v1/amazon/reports/* | 报告管理 |
| amazon_pricing.py | /v1/amazon/pricing/* | 价格查询 |
| amazon_listings.py | /v1/amazon/listings/* | Listing管理 |
| amazon_feeds.py | /v1/amazon/feeds/* | Feed管理 |
| amazon_ads.py | /v1/amazon/ads/* | 广告管理 |

---

## 🔧 技术架构

```
玄机系统 v0.3.0
├── adapters/amazon/
│   ├── sp_api.py      # SP-API 完整适配器
│   └── ads_api.py     # Advertising API 适配器
├── api/v1/
│   ├── amazon_core.py      # 核心接口
│   ├── amazon_catalog.py   # 产品目录
│   ├── amazon_aplus.py     # A+内容
│   ├── amazon_reports.py   # 报告
│   ├── amazon_pricing.py   # 定价
│   ├── amazon_listings.py  # Listing
│   ├── amazon_feeds.py     # Feed
│   └── amazon_ads.py       # 广告
├── models/schemas.py   # 数据模型
└── config/settings.py  # 配置
```

---

## 📊 API 端点列表

### SP-API 端点 (共 20+ 个)

```
# 订单
GET    /v1/amazon/orders
GET    /v1/amazon/orders/{order_id}

# 库存
GET    /v1/amazon/inventory

# 产品目录
GET    /v1/amazon/catalog/items/{asin}
GET    /v1/amazon/catalog/search

# A+内容
GET    /v1/amazon/aplus/content-documents
GET    /v1/amazon/aplus/content-documents/{content_key}
POST   /v1/amazon/aplus/content-documents
POST   /v1/amazon/aplus/content-documents/{content_key}
GET    /v1/amazon/aplus/content-documents/{content_key}/asins
POST   /v1/amazon/aplus/content-documents/{content_key}/asins

# 报告
POST   /v1/amazon/reports
GET    /v1/amazon/reports/{report_id}
GET    /v1/amazon/reports/{report_id}/download

# 定价
GET    /v1/amazon/pricing/competitive
GET    /v1/amazon/pricing/offers/{asin}

# Listing
GET    /v1/amazon/listings/{seller_id}/{sku}
PUT    /v1/amazon/listings/{seller_id}/{sku}
PATCH  /v1/amazon/listings/{seller_id}/{sku}
DELETE /v1/amazon/listings/{seller_id}/{sku}

# Feed
POST   /v1/amazon/feeds
GET    /v1/amazon/feeds/{feed_id}
```

### Advertising API 端点 (共 15+ 个)

```
# 账户
GET    /v1/amazon/ads/profiles
GET    /v1/amazon/ads/profiles/{profile_id}

# Sponsored Products
GET    /v1/amazon/ads/sp/campaigns
GET    /v1/amazon/ads/sp/campaigns/{campaign_id}
POST   /v1/amazon/ads/sp/campaigns
PUT    /v1/amazon/ads/sp/campaigns/{campaign_id}
GET    /v1/amazon/ads/sp/adGroups
POST   /v1/amazon/ads/sp/adGroups
GET    /v1/amazon/ads/sp/keywords
POST   /v1/amazon/ads/sp/keywords
GET    /v1/amazon/ads/sp/productAds

# Sponsored Brands
GET    /v1/amazon/ads/sb/campaigns
POST   /v1/amazon/ads/sb/campaigns

# 报告
POST   /v1/amazon/ads/reports
GET    /v1/amazon/ads/reports/{report_id}
GET    /v1/amazon/ads/reports/{report_id}/download
```

---

## 🚧 当前状态

### 认证状态
| 组件 | 状态 | 说明 |
|------|------|------|
| SP-API LWA | ✅ 通过 | Access Token 正常获取 |
| SP-API 权限 | ⚠️ 受限 | 需要 Seller Central 配置角色权限 |
| Ads API LWA | ✅ 通过 | Advertising 认证可用 |
| Ads API 权限 | ⚠️ 受限 | 需要单独申请广告权限 |

### 受限功能 (等待账户验证)
- 订单查询 (Orders API) - 需要 `Inventory and Order Tracking` 角色
- 库存查询 (FBA Inventory) - 需要 `Inventory and Order Tracking` 角色
- A+内容管理 - 需要品牌注册和 A+ Content 权限
- 广告管理 - 需要 Advertising API 权限

---

## 📝 测试脚本

```bash
# 测试 SP-API 和 Advertising API
cd /root/.openclaw/workspace/xuanji
docker run --rm -v $(pwd):/app xuanji:latest python test_amazon_full.py

# 单独测试认证
docker run --rm -v $(pwd):/app xuanji:latest python test_amazon_auth.py
```

---

## 🚀 下一步行动

### 等待领航员完成:
1. Seller Central 配置 API 角色权限
2. 申请 Advertising API 权限 (如需要)
3. 重新授权获取 Refresh Token

### 我可以继续:
1. 完善错误处理和重试机制
2. 添加更多数据转换器
3. 创建 SDK 文档和使用示例
4. 与灵犀系统集成测试

---

## 📚 参考文档

- [SP-API 官方文档](https://developer-docs.amazon.com/sp-api)
- [Advertising API 官方文档](https://advertising.amazon.com/API/docs)
- [API 端点列表](https://developer-docs.amazon.com/sp-api/docs/sp-api-endpoints)
- [A+ Content API](https://developer-docs.amazon.com/sp-api/docs/selling-partner-api-for-a-content-management)

---

**最后更新**: 2026-03-01 01:15  
**提交记录**: 4 commits, 新增 2000+ 行代码
