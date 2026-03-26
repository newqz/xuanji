# Xuánjī - E-commerce Data Hub

🛒 commerce之玄，数据之机

A unified API layer connecting Amazon SP-API, Shopify Admin API, and TikTok Shop API for the LingXi AI system.

## Features

- **137+ Amazon SP-API Endpoints** - Orders, Inventory, Reports, Listings, A+ Content, Advertising, Finance
- **Shopify GraphQL API** - Products, Orders, Themes, Bulk Operations, A/B Testing
- **TikTok Shop API** - Partner API integration
- **Rate Limiting** - Automatic rate limit handling per platform
- **Caching** - Redis-ready caching layer
- **Monitoring** - Built-in metrics and health checks

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    LingXi System (AI)                       │
│              Task Planning & Coordination                   │
└─────────────────────────┬───────────────────────────────────┘
                          │ HTTP/REST
                          ▼
┌─────────────────────────────────────────────────────────────┐
│                      Xuánjī v0.4.0                          │
│                   E-commerce Data Hub                      │
├─────────────────────────────────────────────────────────────┤
│  API Catalog ─── Dynamic discovery of all endpoints        │
├─────────────────────────────────────────────────────────────┤
│  Amazon SP-API  │  Shopify GraphQL  │  TikTok Shop        │
│  137+ endpoints │  15+ mutations   │  Partner API         │
└─────────────────────────────────────────────────────────────┘
```

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
cp .env.example .env
# Edit .env with your API credentials
```

### 3. Run

```bash
# Development
uvicorn src.api.main:app --reload --port 8000

# Production
uvicorn src.api.main:app --host 0.0.0.0 --port 8000 --workers 4
```

### 4. Access API Docs

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## API Endpoints

### Amazon SP-API

| Category | Endpoints | Description |
|----------|-----------|-------------|
| Core | Orders, Inventory | Order & inventory management |
| Catalog | Products, Items | Catalog browsing |
| Listings | FBA, SKU | Listing management |
| Pricing | Competition | Price analysis |
| Reports | Analytics | Business reports |
| A+ Content | Pages, Metadata | Enhanced content |
| Advertising | SP, SB, SD | PPC campaigns |
| Finance | Orders, Settlements | Financial data |
| Brand Analytics | Keywords, Traffic | Market insights |
| FBA Inbound | Shipments | Inbound shipping |

### Shopify

| Category | Operations | Description |
|----------|------------|-------------|
| Products | CRUD, Metafields | Product management |
| Orders | Fulfillment, Risks | Order processing |
| Themes | Assets, Settings | Store customization |
| Bulk | Operations | Batch processing |
| A/B Testing | Experiments | Conversion optimization |

### TikTok Shop

| Category | Description |
|----------|-------------|
| Products | Product catalog |
| Orders | Order management |
| Webhooks | Event subscriptions |

## Example Usage

```python
import requests

# List Amazon orders
response = requests.get(
    "http://localhost:8000/v1/amazon/orders",
    params={"marketplace": "ATVPDKIKX0DER", "limit": 50}
)
orders = response.json()

# Create Shopify product
response = requests.post(
    "http://localhost:8000/v1/shopify/products",
    json={"title": "New Product", "body_html": "<strong>Great product!</strong>"}
)
```

## Development

```bash
# Run tests
pytest tests/ -v

# Run specific test
pytest tests/test_amazon_connection.py -v
```

## License

MIT License - 新千竹文化 (XinQianZhu Culture)
