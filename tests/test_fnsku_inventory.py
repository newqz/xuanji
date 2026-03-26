#!/usr/bin/env python3
"""
测试：查询指定 FNSKU 的 FBA 库存
"""
import asyncio
import sys
sys.path.insert(0, '/root/.openclaw/workspace/xuanji')

from adapters.amazon.sp_api import amazon_client


async def test_fnsku_inventory():
    """查询指定 FNSKU 的库存"""
    print("🧪 FNSKU 库存查询测试")
    print("=" * 60)
    
    # 用户提供的 FNSKU
    fnsku = "B0DTK2TFJ5"
    
    print(f"\n1️⃣ 查询 FNSKU: {fnsku}")
    print("   注意: FBA Inventory API 使用 sellerSku 参数，不是 FNSKU")
    print("   先尝试直接查询...")
    
    try:
        # 方法1: 直接尝试用 FNSKU 作为 SKU 查询
        inventory = await amazon_client.get_inventory(sku_list=[fnsku])
        print(f"   ✅ 查询成功！")
        print(f"   📊 返回 {len(inventory)} 条记录")
        
        if inventory:
            for inv in inventory:
                print(f"\n   📋 库存详情:")
                print(f"      SKU: {inv.sku}")
                print(f"      ASIN: {inv.asin}")
                print(f"      FNSKU: {fnsku}")
                print(f"      可售: {inv.quantity_available}")
                print(f"      在途: {inv.quantity_inbound}")
                print(f"      预留: {inv.quantity_reserved}")
                print(f"      仓库: {inv.warehouse_id}")
        else:
            print("   ⚠️  未找到该 FNSKU 的库存")
            print("\n   💡 可能原因:")
            print("      1. FNSKU 和 sellerSku 不同")
            print("      2. 需要使用 Reports API 获取完整库存列表")
            print("      3. 该商品不在当前 marketplace")
            
    except Exception as e:
        print(f"   ❌ 查询失败: {e}")
        import traceback
        traceback.print_exc()
    
    # 2. 尝试查询所有库存，看是否能找到匹配的
    print(f"\n2️⃣ 查询所有 FBA 库存，寻找匹配...")
    try:
        all_inventory = await amazon_client.get_inventory()
        print(f"   ✅ 查询成功！")
        print(f"   📊 共 {len(all_inventory)} 条记录")
        
        if all_inventory:
            print(f"\n   📋 所有库存 SKU 列表 (前10个):")
            for i, inv in enumerate(all_inventory[:10]):
                print(f"      [{i+1}] SKU: {inv.sku}, ASIN: {inv.asin}")
                
            # 查找是否有匹配的
            # 注意: FNSKU 通常以 B0 开头，可能与 ASIN 格式相似
            matching = [inv for inv in all_inventory if fnsku in (inv.sku, inv.asin or '')]
            if matching:
                print(f"\n   🎯 找到匹配 FNSKU '{fnsku}' 的库存:")
                for inv in matching:
                    print(f"      SKU: {inv.sku}")
                    print(f"      可售: {inv.quantity_available}")
        else:
            print("   ⚠️  该账户没有 FBA 库存记录")
            
    except Exception as e:
        print(f"   ❌ 查询失败: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n" + "=" * 60)
    print("✅ FNSKU 库存查询测试完成！")
    
    print("\n💡 建议:")
    print("   如果在 Seller Central 看到有库存但 API 返回空，可能原因:")
    print("   1. FNSKU ≠ sellerSku (需要使用 Seller SKU)")
    print("   2. 库存属于不同的 marketplace")
    print("   3. API 权限限制 (需要 Inventory and Order Tracking 角色)")
    print("   4. 尝试使用 Reports API: GET_FBA_INVENTORY_PLANNING_DATA")
    
    return True


if __name__ == "__main__":
    result = asyncio.run(test_fnsku_inventory())
    sys.exit(0 if result else 1)
