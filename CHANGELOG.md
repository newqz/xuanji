# Changelog

All notable changes to Xuánjī E-commerce Data Hub.

## [0.4.0] - 2026-03-03

### 🚀 Major Update: LingXi-Xuánjī Coordination Architecture v2.0

#### API Catalog Service (Core Feature)
- **New `/api/catalog` endpoint**: Auto-exposes metadata for all available APIs
- **Dynamic API Discovery**: LingXi can automatically discover and call all Xuánjī APIs
- **Multi-platform Support**: Exposes both Amazon SP-API and Shopify GraphQL APIs
- **Version Tagging**: Clearly marks v0.4.0 new APIs

#### Supported APIs

**Amazon SP-API (22+ endpoints)**
- Core: Orders, Inventory, Reports, Listings, A+ Content
- v0.4.0 additions:
  - `get_sales_data` - Data Kiosk sales analytics
  - `create_supply_source` / `list_supply_sources` - Multi-location inventory
  - `create_restricted_data_token` - Restricted data token
  - `send_solicitation` - Auto review request
  - `create_upload_destination` - File upload

**Shopify GraphQL API (15+ endpoints)**
- Core: Products, Orders, Themes, Bulk Operations
- v0.4.0 additions:
  - `optimize_homepage` - Homepage optimization
  - `create_ab_test` / `get_ab_test_results` - A/B test management

**TikTok Shop API**
- Reserved, in planning

#### Architecture Improvements
- **Metadata-driven**: Upgraded from hardcoded mapping to dynamic discovery
- **Zero-config Extension**: New APIs auto-exposed without code changes
- **Backward Compatible**: All existing endpoints preserved

### 🔧 Amazon SP-API Adapter Refactoring
- **Removed legacy code**: Cleaned up `sign_request()` and AWS credentials
- **Error handling**: Complete retry mechanism
  - 429 Rate limit: Auto-read Retry-After header and retry
  - 401 Token expired: Auto-refresh token and retry
  - 500/502/503/504: Exponential backoff retry
- **Rate limiting**: New `rate_limiter.py` module
- **Concurrency safety**: `AmazonAuth` class with `asyncio.Lock`

### 📚 New Documentation
- `docs/LINGXI_XUANJI_INTEGRATION_V2.md` - LingXi-Xuánjī Coordination Architecture v2.0
- `docs/SELF_AUTHORIZATION.md` - Self-authorization guide

---

## [0.3.0] - 2026-03-01

### ✨ New Features
- Phase 2 complete: Full Amazon SP-API functionality
- 137 API endpoints ready
- A+ Content API support
- Feeds API support
- Enhanced Reports API

### 🎉 Shopify Homepage Optimization Complete Solution

#### Module 1: Theme Management (12 endpoints)
- Get theme list and details
- Theme file CRUD operations
- Publish/switch themes
- Homepage template reading

#### Module 2: Homepage Optimization (10 endpoints)
- Homepage structure analysis (0-100 score)
- AI content generation (Hero/Products/Reviews)
- SEO optimization suggestions
- One-click optimization

#### Module 3: Asset Management (7 endpoints)
- Image upload to Shopify CDN
- URL/Base64 upload support
- Alt text SEO optimization
- Asset statistics

#### Module 4: A/B Testing (8 endpoints)
- Create test variants
- Auto-generate optimized versions
- Traffic allocation
- Event tracking
- Results analysis
- Apply winning variant

**Test Results**: 100% pass rate (19/19 tests)

---

## [0.2.0] - 2026-02-28

### ✨ New Features
- Shopify GraphQL API integration
- Theme manager added
- Homepage optimizer added
- A/B test manager added

---

## [0.1.0] - 2026-02-28

### ✨ Initial Release
- Project initialization
- Basic framework setup
- FastAPI service
- Amazon SP-API basic functionality
