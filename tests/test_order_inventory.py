#!/usr/bin/env python3
"""
测试：从订单获取 SKU，再查询 FBA 库存
"""
import asyncio
import sys
sys.path.insert(0, '/root/.openclaw/workspace/xuanji')

from datetime import datetime, timedelta
from adapters.amazon.sp_api import amazon_client


async def test_order_then_inventory():
    """先获取订单，再用订单中的 SKU 查询库存"""
    print("🧪 测试：订单 → SKU → 库存")
    print("=" * 60)
    
    # 1. 获取最近订单
    print("\n1️⃣ 获取最近订单...")
    try:
        created_after = datetime.utcnow() - timedelta(days=30)
        orders = await amazon_client.get_orders(
            created_after=created_after,
            max_results=10
        )
        print(f"   ✅ 获取到 {len(orders)} 个订单")
        
        if not orders:
            print("   ❌ 没有订单，无法获取 SKU")
            return False
        
        # 获取第一个订单的详情（包含商品）
        order = orders[0]
        print(f"   📦 订单: {order.order_id}")
        print(f"   📅 日期: {order.order_date}")
        print(f"   📊 状态: {order.status.value}")
        
        # 获取订单商品
        print("\n2️⃣ 获取订单商品...")
        items = await amazon_client.get_order_items(order.order_id)
        print(f"   ✅ 订单包含 {len(items)} 个商品")
        
        if not items:
            print("   ❌ 订单没有商品")
            return False
        
        # 获取第一个商品的 SKU
        item = items[0]
        sku = item.sku
        print(f"   🏷️  SKU: {sku}")
        print(f"   📛 名称: {item.product_name[:50]}...")
        print(f"   🔢 数量: {item.quantity}")
        
    except Exception as e:
        print(f"   ❌ 获取订单失败: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # 3. 用这个 SKU 查询 FBA 库存
    print(f"\n3️⃣ 查询 SKU '{sku}' 的 FBA 库存...")
    try:
        inventory = await amazon_client.get_inventory(sku_list=[sku])
        print(f"   ✅ 库存查询成功")
        print(f"   📊 返回 {len(inventory)} 条库存记录")
        
        if inventory:
            inv = inventory[0]
            print(f"\n   📋 库存详情:")
            print(f"      SKU: {inv.sku}")
            print(f"      ASIN: {inv.asin}")
            print(f"      可售: {inv.quantity_available}")
            print(f"      在途: {inv.quantity_inbound}")
            print(f"      预留: {inv.quantity_reserved}")
            print(f"      仓库: {inv.warehouse_id}")
        else:
            print("   ⚠️ 该 SKU 没有 FBA 库存记录")
        
    except Exception as e:
        print(f"   ❌ 库存查询失败: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    print("\n" + "=" * 60)
    print("✅ 测试完成！")
    return True


if __name__ == "__main__":
    result = asyncio.run(test_order_then_inventory())
    sys.exit(0 if result else 1)
