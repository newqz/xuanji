#!/usr/bin/env python3
"""
测试 Data Kiosk API 和 Supply Sources API
"""
import sys
sys.path.insert(0, '/root/.openclaw/workspace/xuanji')

print("🧪 测试 v0.4.0 新增 API")
print("=" * 60)

# 测试 1: 导入检查
print("\n1️⃣ 测试模块导入...")
try:
    from adapters.amazon.data_kiosk_api import DataKioskAPI
    from adapters.amazon.supply_sources_api import SupplySourcesAPI
    print("   ✅ DataKioskAPI 导入成功")
    print("   ✅ SupplySourcesAPI 导入成功")
except Exception as e:
    print(f"   ❌ 导入失败: {e}")
    sys.exit(1)

# 测试 2: 类结构检查
print("\n2️⃣ 检查类结构...")
try:
    # DataKioskAPI 方法检查
    methods = ['create_query', 'get_query', 'get_query_results', 
               'get_sales_by_asin', 'get_sales_by_date', 'wait_for_query_completion']
    for method in methods:
        if hasattr(DataKioskAPI, method):
            print(f"   ✅ DataKioskAPI.{method} 存在")
        else:
            print(f"   ❌ DataKioskAPI.{method} 缺失")
    
    # SupplySourcesAPI 方法检查
    methods = ['create_supply_source', 'update_supply_source', 'get_supply_source',
               'list_supply_sources', 'delete_supply_source']
    for method in methods:
        if hasattr(SupplySourcesAPI, method):
            print(f"   ✅ SupplySourcesAPI.{method} 存在")
        else:
            print(f"   ❌ SupplySourcesAPI.{method} 缺失")
            
except Exception as e:
    print(f"   ❌ 检查失败: {e}")

print("\n" + "=" * 60)
print("✅ v0.4.0 API 模块结构测试完成!")
print("\n📋 新增模块:")
print("   1. Data Kiosk API - GraphQL 销售数据查询")
print("   2. Supply Sources API - 多地点库存管理")
print("\n💡 实际 API 调用测试需要 Amazon 凭证")
