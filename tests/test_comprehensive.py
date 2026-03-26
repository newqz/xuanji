#!/usr/bin/env python3
"""
测试：综合 API 测试
测试 Orders, Catalog, Pricing 等多个 API
"""
import asyncio
import sys
sys.path.insert(0, '/root/.openclaw/workspace/xuanji')

from datetime import datetime, timedelta
from adapters.amazon.sp_api import amazon_client


async def test_comprehensive():
    """综合 API 测试"""
    print("🧪 玄机系统 SP-API 综合测试")
    print("=" * 60)
    
    results = []
    
    # 1. Orders API
    print("\n1️⃣ Orders API - 获取订单...")
    try:
        orders = await amazon_client.get_orders(
            created_after=datetime.utcnow() - timedelta(days=30),
            max_results=5
        )
        print(f"   ✅ 成功获取 {len(orders)} 个订单")
        if orders:
            order = orders[0]
            print(f"   📦 最新订单: {order.order_id} ({order.status.value})")
            print(f"   💰 金额: {order.total} {order.currency}")
        results.append(("Orders API", True, f"{len(orders)} 个订单"))
    except Exception as e:
        print(f"   ❌ 失败: {e}")
        results.append(("Orders API", False, str(e)))
    
    # 2. Order Items API
    print("\n2️⃣ Order Items API - 获取订单商品...")
    try:
        if orders:
            items = await amazon_client.get_order_items(orders[0].order_id)
            print(f"   ✅ 成功获取 {len(items)} 个商品")
            if items:
                item = items[0]
                print(f"   🏷️  SKU: {item.sku}")
                print(f"   📛 名称: {item.product_name[:40]}...")
                print(f"   🔢 数量: {item.quantity}")
            results.append(("Order Items API", True, f"{len(items)} 个商品"))
        else:
            print("   ⚠️ 跳过（无订单）")
            results.append(("Order Items API", None, "无订单"))
    except Exception as e:
        print(f"   ❌ 失败: {e}")
        results.append(("Order Items API", False, str(e)))
    
    # 3. Catalog API
    print("\n3️⃣ Catalog API - 查询产品目录...")
    try:
        if items and items[0].asin:
            asin = items[0].asin
            product = await amazon_client.get_catalog_item(
                asin=asin,
                included_data=["summaries", "attributes"]
            )
            print(f"   ✅ 查询成功")
            title = product.get('summaries', [{}])[0].get('itemName', 'N/A')
            print(f"   📛 产品: {title[:50]}...")
            brand = product.get('attributes', {}).get('brand', {}).get('value', 'N/A')
            print(f"   🏷️  品牌: {brand}")
            results.append(("Catalog API", True, f"ASIN: {asin}"))
        else:
            print("   ⚠️ 跳过（无ASIN）")
            results.append(("Catalog API", None, "无ASIN"))
    except Exception as e:
        print(f"   ❌ 失败: {e}")
        results.append(("Catalog API", False, str(e)))
    
    # 4. Pricing API - Competitive Pricing
    print("\n4️⃣ Pricing API - 竞争价格...")
    try:
        if items and items[0].asin:
            asin = items[0].asin
            pricing = await amazon_client.get_competitive_pricing([asin])
            print(f"   ✅ 查询成功")
            print(f"   📊 返回 {len(pricing)} 条价格信息")
            results.append(("Pricing API", True, f"{len(pricing)} 条价格"))
        else:
            print("   ⚠️ 跳过（无ASIN）")
            results.append(("Pricing API", None, "无ASIN"))
    except Exception as e:
        print(f"   ❌ 失败: {e}")
        results.append(("Pricing API", False, str(e)))
    
    # 5. 打印限流信息
    print("\n5️⃣ 限流状态...")
    try:
        limit = amazon_client.rate_limiter.get_limit('orders')
        remaining = amazon_client.rate_limiter.get_remaining('orders')
        if limit:
            print(f"   📊 Orders API: {remaining}/{limit} 剩余请求")
        else:
            print(f"   ⚠️ 无限流信息（可能需要先调用API）")
    except Exception as e:
        print(f"   ⚠️ 获取限流信息失败: {e}")
    
    # 6. 总结
    print("\n" + "=" * 60)
    print("📊 测试结果汇总")
    print("=" * 60)
    
    success_count = sum(1 for _, status, _ in results if status is True)
    fail_count = sum(1 for _, status, _ in results if status is False)
    skip_count = sum(1 for _, status, _ in results if status is None)
    
    for name, status, msg in results:
        if status is True:
            print(f"   ✅ {name}: {msg}")
        elif status is False:
            print(f"   ❌ {name}: {msg}")
        else:
            print(f"   ⚠️  {name}: {msg}")
    
    print("\n" + "-" * 60)
    print(f"总计: {success_count} 成功, {fail_count} 失败, {skip_count} 跳过")
    
    if success_count > 0 and fail_count == 0:
        print("\n🎉 所有测试通过！")
        return True
    elif success_count > 0:
        print("\n⚠️  部分测试通过，有需要关注的失败项")
        return True
    else:
        print("\n❌ 测试失败")
        return False


if __name__ == "__main__":
    result = asyncio.run(test_comprehensive())
    sys.exit(0 if result else 1)
