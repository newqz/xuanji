#!/usr/bin/env python3
"""
测试：获取订单 SKU 并尝试多种方式查询库存
"""
import asyncio
import sys
sys.path.insert(0, '/root/.openclaw/workspace/xuanji')

from datetime import datetime, timedelta
from adapters.amazon.sp_api import amazon_client


async def test_inventory_methods():
    """测试多种库存查询方式"""
    print("🧪 测试多种库存查询方式")
    print("=" * 60)
    
    # 1. 先获取一个 SKU
    print("\n1️⃣ 从订单获取 SKU...")
    try:
        orders = await amazon_client.get_orders(
            created_after=datetime.utcnow() - timedelta(days=30),
            max_results=5
        )
        
        if not orders:
            print("   ❌ 没有订单")
            return False
        
        # 获取第一个有商品的订单
        sku = None
        for order in orders:
            items = await amazon_client.get_order_items(order.order_id)
            if items:
                sku = items[0].sku
                asin = items[0].asin
                print(f"   ✅ 获取到 SKU: {sku}")
                print(f"   ✅ 获取到 ASIN: {asin}")
                break
        
        if not sku:
            print("   ❌ 无法获取 SKU")
            return False
            
    except Exception as e:
        print(f"   ❌ 获取订单失败: {e}")
        return False
    
    # 2. 方法1: 查询所有库存（不带 SKU 过滤）
    print("\n2️⃣ 方法1: 查询所有 FBA 库存...")
    try:
        inventory = await amazon_client.get_inventory()
        print(f"   ✅ 查询成功，返回 {len(inventory)} 条记录")
        
        if inventory:
            print("\n   📋 前3条库存记录:")
            for i, inv in enumerate(inventory[:3]):
                print(f"      [{i+1}] SKU: {inv.sku}, 可售: {inv.quantity_available}")
                
            # 查找是否包含我们的 SKU
            matching = [inv for inv in inventory if inv.sku == sku]
            if matching:
                print(f"\n   🎯 找到匹配 SKU '{sku}' 的库存:")
                inv = matching[0]
                print(f"      可售: {inv.quantity_available}")
                print(f"      在途: {inv.quantity_inbound}")
                print(f"      预留: {inv.quantity_reserved}")
        else:
            print("   ⚠️ 没有库存记录")
            
    except Exception as e:
        print(f"   ❌ 查询失败: {e}")
    
    # 3. 方法2: 尝试用 ASIN 查询（如果有）
    if asin:
        print(f"\n3️⃣ 方法2: 用 ASIN '{asin}' 查询产品信息...")
        try:
            product = await amazon_client.get_catalog_item(asin)
            print(f"   ✅ 查询成功")
            title = product.get('summaries', [{}])[0].get('itemName', 'N/A')
            print(f"   📛 产品: {title[:60]}...")
        except Exception as e:
            print(f"   ⚠️ 查询失败: {e}")
    
    print("\n" + "=" * 60)
    print("✅ 测试完成！")
    return True


if __name__ == "__main__":
    result = asyncio.run(test_inventory_methods())
    sys.exit(0 if result else 1)
