#!/usr/bin/env python3
"""
测试：修复后的 FBA Inventory API
添加了 granularityType 和 granularityId 参数
"""
import asyncio
import sys
sys.path.insert(0, '/root/.openclaw/workspace/xuanji')

from adapters.amazon.sp_api import amazon_client


async def test_fba_inventory_fixed():
    """测试修复后的 FBA Inventory API"""
    print("🧪 FBA Inventory API 修复测试")
    print("=" * 60)
    print("\n修复内容: 添加了 granularityType 和 granularityId 参数")
    print("=" * 60)
    
    # 1. 测试查询所有库存
    print("\n1️⃣ 查询所有 FBA 库存...")
    try:
        inventory = await amazon_client.get_inventory()
        print(f"   ✅ 查询成功！")
        print(f"   📊 返回 {len(inventory)} 条库存记录")
        
        if inventory:
            print(f"\n   📋 前3条库存记录:")
            for i, inv in enumerate(inventory[:3]):
                print(f"      [{i+1}] SKU: {inv.sku}")
                print(f"          ASIN: {inv.asin}")
                print(f"          可售: {inv.quantity_available}")
                print(f"          在途: {inv.quantity_inbound}")
                print(f"          仓库: {inv.warehouse_id}")
        else:
            print("   ⚠️  该账户没有 FBA 库存")
            
    except Exception as e:
        print(f"   ❌ 查询失败: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # 2. 如果上面成功，尝试用 SKU 过滤
    if inventory:
        test_sku = inventory[0].sku
        print(f"\n2️⃣ 用 SKU '{test_sku}' 查询特定库存...")
        try:
            filtered = await amazon_client.get_inventory(sku_list=[test_sku])
            print(f"   ✅ 查询成功！")
            print(f"   📊 返回 {len(filtered)} 条记录")
            
            if filtered:
                inv = filtered[0]
                print(f"\n   📋 库存详情:")
                print(f"      SKU: {inv.sku}")
                print(f"      ASIN: {inv.asin}")
                print(f"      可售数量: {inv.quantity_available}")
                print(f"      在途数量: {inv.quantity_inbound}")
                print(f"      预留数量: {inv.quantity_reserved}")
                print(f"      仓库ID: {inv.warehouse_id}")
                print(f"      状况: {inv.condition}")
                
        except Exception as e:
            print(f"   ❌ 查询失败: {e}")
            import traceback
            traceback.print_exc()
    
    print("\n" + "=" * 60)
    print("✅ FBA Inventory API 修复测试完成！")
    return True


if __name__ == "__main__":
    result = asyncio.run(test_fba_inventory_fixed())
    sys.exit(0 if result else 1)
