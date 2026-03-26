#!/usr/bin/env python3
"""
Amazon SP-API 连接测试脚本
验证凭证并测试核心API端点
"""
import asyncio
import sys
sys.path.insert(0, '/root/.openclaw/workspace/xuanji')

from datetime import datetime, timedelta
from adapters.amazon.sp_api import amazon_client


async def test_connection():
    """测试Amazon SP-API连接"""
    print("🧪 测试 Amazon SP-API 连接...")
    print("=" * 50)
    
    try:
        # 1. 测试认证（获取Access Token）
        print("\n1️⃣ 测试 LWA 认证...")
        access_token = await amazon_client.auth.get_access_token()
        if access_token:
            print(f"   ✅ Access Token 获取成功")
            print(f"   📝 Token 前缀: {access_token[:20]}...")
        else:
            print("   ❌ 无法获取 Access Token")
            return False
        
        # 2. 测试订单API
        print("\n2️⃣ 测试 Orders API...")
        try:
            created_after = datetime.utcnow() - timedelta(days=7)
            orders = await amazon_client.get_orders(
                created_after=created_after,
                max_results=5
            )
            print(f"   ✅ 订单查询成功")
            print(f"   📦 最近7天订单数: {len(orders)}")
            if orders:
                print(f"   📝 最新订单: {orders[0].order_id} ({orders[0].status.value})")
        except Exception as e:
            print(f"   ⚠️ 订单API异常: {e}")
        
        # 3. 测试库存API
        print("\n3️⃣ 测试 FBA Inventory API...")
        try:
            inventory = await amazon_client.get_inventory()
            print(f"   ✅ 库存查询成功")
            print(f"   📊 FBA SKU数量: {len(inventory)}")
            if inventory:
                print(f"   📝 示例SKU: {inventory[0].sku}")
                print(f"   📦 可售数量: {inventory[0].quantity_available}")
        except Exception as e:
            print(f"   ⚠️ 库存API异常: {e}")
        
        print("\n" + "=" * 50)
        print("✅ Amazon SP-API 连接测试完成！")
        return True
        
    except Exception as e:
        print(f"\n❌ 连接失败: {e}")
        return False


if __name__ == "__main__":
    result = asyncio.run(test_connection())
    sys.exit(0 if result else 1)
