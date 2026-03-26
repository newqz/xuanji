# Amazon SP-API 使用示例集
## 版本: v0.3.1
## 适用: 玄机系统

---

## 🚀 快速开始

### 初始化客户端

```python
import asyncio
from xuanji.adapters.amazon.sp_api import AmazonSPAPI

# 方式1: 使用默认配置 (从环境变量读取)
client = AmazonSPAPI()

# 方式2: 指定市场和区域
client = AmazonSPAPI(
    marketplace="ATVPDKIKX0DER",  # 美国站
    region="NA"
)

# 方式3: 使用沙箱环境 (测试)
client = AmazonSPAPI(use_sandbox=True)
```

---

## 📦 订单管理 (Orders API)

### 获取最近7天的订单

```python
from datetime import datetime, timedelta

async def get_recent_orders():
    # 自动获取最近7天
    orders = await client.get_orders(max_results=50)
    
    for order in orders:
        print(f"订单ID: {order.order_id}")
        print(f"状态: {order.status}")
        print(f"总金额: {order.total} {order.currency}")
        print("---")
```

### 获取指定时间范围的订单

```python
async def get_orders_by_date():
    from datetime import datetime
    
    created_after = datetime(2026, 3, 1)
    created_before = datetime(2026, 3, 3)
    
    orders = await client.get_orders(
        created_after=created_after,
        created_before=created_before,
        order_status="Shipped",  # 只获取已发货订单
        max_results=100
    )
    
    return orders
```

### 获取订单详情和商品

```python
async def get_order_details(order_id: str):
    # 获取订单详情
    order = await client.get_order(order_id)
    
    print(f"买家: {order.buyer_name}")
    print(f"订单日期: {order.order_date}")
    print(f"配送地址: {order.shipping_address}")
    
    # 订单已包含商品列表
    for item in order.items:
        print(f"  - {item.product_name}")
        print(f"    SKU: {item.sku}, ASIN: {item.asin}")
        print(f"    数量: {item.quantity}, 单价: {item.unit_price}")
```

---

## 📊 库存管理 (FBA Inventory)

### 获取所有FBA库存

```python
async def get_all_inventory():
    inventory_list = await client.get_inventory()
    
    for inv in inventory_list:
        print(f"SKU: {inv.sku}")
        print(f"ASIN: {inv.asin}")
        print(f"可售数量: {inv.quantity_available}")
        print(f"在途数量: {inv.quantity_inbound}")
        print(f"预留数量: {inv.quantity_reserved}")
        print("---")
```

### 查询特定SKU库存

```python
async def get_sku_inventory(sku_list: List[str]):
    inventory = await client.get_inventory(sku_list=sku_list)
    return inventory
```

---

## 🔍 产品目录 (Catalog Items)

### 查询产品详情

```python
async def get_product_info(asin: str):
    product = await client.get_catalog_item(
        asin=asin,
        included_data=["summaries", "attributes", "images", "salesRanks"]
    )
    
    print(f"标题: {product.get('summaries', [{}])[0].get('itemName')}")
    print(f"品牌: {product.get('attributes', {}).get('brand', {}).get('value')}")
    print(f"分类: {product.get('salesRanks', [{}])[0].get('displayName')}")
```

### 搜索产品

```python
async def search_products(keywords: str):
    items = await client.search_catalog_items(
        keywords=keywords,
        max_results=10
    )
    
    for item in items:
        print(f"ASIN: {item.get('asin')}")
        print(f"标题: {item.get('itemName')}")
        print("---")
```

---

## 💰 价格管理 (Pricing)

### 获取竞争价格

```python
async def check_competitive_price(asins: List[str]):
    pricing_data = await client.get_competitive_pricing(asins)
    
    for data in pricing_data:
        asin = data.get('ASIN')
        competitive_prices = data.get('Product', {}).get('CompetitivePricing', {}).get('CompetitivePrices', [])
        
        for price in competitive_prices:
            condition = price.get('condition')
            price_amount = price.get('Price', {}).get('LandedPrice', {}).get('Amount')
            print(f"ASIN: {asin}, 状况: {condition}, 价格: {price_amount}")
```

### 获取购物车价格

```python
async def get_buybox_price(asin: str):
    offers = await client.get_item_offers(
        asin=asin,
        item_condition="New"
    )
    
    summary = offers.get('payload', {}).get('Summary', {})
    buybox_price = summary.get('BuyBoxPrices', [{}])[0].get('LandedPrice', {}).get('Amount')
    
    print(f"购物车价格: {buybox_price}")
    return buybox_price
```

---

## 📝 Listing 管理

### 获取Listing详情

```python
async def get_listing(seller_id: str, sku: str):
    listing = await client.get_listing_item(seller_id, sku)
    
    print(f"SKU: {sku}")
    print(f"状态: {listing.get('status')}")
    print(f"属性: {listing.get('attributes', {})}")
```

### 更新Listing价格

```python
async def update_price(seller_id: str, sku: str, new_price: float):
    patches = [
        {
            "op": "replace",
            "path": "/attributes/purchasable_offer",
            "value": [{
                "marketplace_id": client.marketplace,
                "currency": "USD",
                "our_price": [{"schedule": [{"value_with_tax": new_price}]}]
            }]
        }
    ]
    
    result = await client.patch_listing_item(seller_id, sku, patches)
    print(f"更新结果: {result}")
```

---

## 📈 报告管理 (Reports)

### 创建并下载订单报告

```python
async def download_orders_report():
    from datetime import datetime, timedelta
    
    # 1. 创建报告
    report_response = await client.create_report(
        report_type="GET_FLAT_FILE_ALL_ORDERS_DATA_BY_ORDER_DATE_GENERAL",
        data_start_time=datetime.now() - timedelta(days=7),
        data_end_time=datetime.now()
    )
    
    report_id = report_response.get('reportId')
    print(f"报告ID: {report_id}")
    
    # 2. 轮询报告状态
    import asyncio
    
    for _ in range(30):  # 最多等待30次
        await asyncio.sleep(10)  # 每10秒检查一次
        
        report = await client.get_report(report_id)
        status = report.get('processingStatus')
        print(f"报告状态: {status}")
        
        if status == 'DONE':
            document_id = report.get('reportDocumentId')
            break
        elif status == 'FATAL':
            raise Exception("报告生成失败")
    
    # 3. 下载报告
    if document_id:
        content = await client.download_report(document_id)
        print(f"报告内容前500字符: {content[:500]}")
        return content
```

### 创建库存报告

```python
async def download_inventory_report():
    report_response = await client.create_report(
        report_type="GET_MERCHANT_LISTINGS_ALL_DATA"
    )
    
    # ... 同上轮询和下载
```

---

## 🎨 A+ 内容管理

### 创建A+内容

```python
async def create_aplus_content(marketplace_id: str):
    content_data = {
        "name": "品牌故事",
        "contentType": "EBC",
        "locale": "en-US",
        "contentModuleList": [
            {
                "contentModuleType": "StandardImageTextOverlay",
                "standardImageTextOverlay": {
                    "overlayColor": "Dark",
                    "overlayText": "品牌标语"
                }
            }
        ]
    }
    
    result = await client.create_content_document(
        marketplace_id=marketplace_id,
        content_data=content_data
    )
    
    content_key = result.get('contentReferenceKey')
    print(f"A+内容已创建: {content_key}")
    return content_key
```

### 关联A+内容到ASIN

```python
async def assign_aplus_to_asin(content_key: str, marketplace_id: str, asins: List[str]):
    result = await client.post_content_document_asin_relations(
        content_reference_key=content_key,
        marketplace_id=marketplace_id,
        asin_list=asins
    )
    print(f"已关联到 {len(asins)} 个ASIN")
```

---

## 💵 费用估算

### 计算产品费用

```python
async def calculate_fees(asin: str, price: float):
    fees = await client.get_my_fees_estimate_for_asin(
        asin=asin,
        price=price,
        currency="USD"
    )
    
    fee_detail = fees.get('FeesEstimate', {}).get('FeeDetails', [])
    
    for fee in fee_detail:
        fee_type = fee.get('FeeType')
        amount = fee.get('FeeAmount', {}).get('Amount')
        print(f"{fee_type}: ${amount}")
    
    total_fees = fees.get('FeesEstimate', {}).get('TotalFeesEstimate', {}).get('Amount')
    print(f"总费用: ${total_fees}")
    
    return total_fees
```

---

## 🔄 限流管理

### 监控API限流状态

```python
async def monitor_rate_limits():
    # 查询前先调用一次API
    await client.get_orders(max_results=1)
    
    # 查看限流信息
    print("=== Orders API 限流信息 ===")
    print(f"限流: {client.rate_limiter.get_limit('orders')} 请求/秒")
    print(f"剩余: {client.rate_limiter.get_remaining('orders')}")
    
    # 检查是否需要节流
    if client.rate_limiter.should_throttle('orders'):
        wait_time = client.rate_limiter.get_wait_time('orders')
        print(f"建议等待: {wait_time} 秒")
```

---

## 🛡️ 错误处理

### 处理常见错误

```python
from httpx import HTTPStatusError

async def safe_api_call():
    try:
        orders = await client.get_orders()
        return orders
    except HTTPStatusError as e:
        if e.response.status_code == 429:
            print("触发限流，系统会自动重试")
        elif e.response.status_code == 401:
            print("Token过期，系统会自动刷新")
        else:
            print(f"API错误: {e}")
    except Exception as e:
        print(f"其他错误: {e}")
```

---

## 📚 完整示例脚本

```python
#!/usr/bin/env python3
"""
玄机系统 - Amazon SP-API 完整示例
"""
import asyncio
from datetime import datetime, timedelta
from xuanji.adapters.amazon.sp_api import AmazonSPAPI

async def main():
    # 初始化客户端
    client = AmazonSPAPI()
    
    print("=== 玄机系统 Amazon SP-API 示例 ===\n")
    
    # 1. 获取最近订单
    print("1. 获取最近订单...")
    orders = await client.get_orders(max_results=5)
    print(f"   获取到 {len(orders)} 个订单\n")
    
    # 2. 获取库存
    print("2. 获取FBA库存...")
    inventory = await client.get_inventory()
    print(f"   获取到 {len(inventory)} 个SKU\n")
    
    # 3. 查询产品
    print("3. 查询产品信息...")
    try:
        product = await client.get_catalog_item("B08N5WRWNW")
        print(f"   产品: {product.get('summaries', [{}])[0].get('itemName', 'N/A')[:50]}...\n")
    except Exception as e:
        print(f"   查询失败: {e}\n")
    
    # 4. 检查限流
    print("4. 限流状态...")
    limit = client.rate_limiter.get_limit('orders')
    remaining = client.rate_limiter.get_remaining('orders')
    print(f"   Orders API: {remaining}/{limit}\n")
    
    print("=== 示例完成 ===")

if __name__ == "__main__":
    asyncio.run(main())
```

---

*最后更新: 2026-03-03*
*适用版本: 玄机系统 v0.3.1+*
