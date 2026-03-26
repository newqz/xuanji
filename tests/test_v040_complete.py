#!/usr/bin/env python3
"""
玄机系统 v0.4.0 完整测试
测试所有新增的 API 模块
"""
import sys
sys.path.insert(0, '/root/.openclaw/workspace/xuanji')

print("🧪 玄机系统 v0.4.0 完整测试")
print("=" * 70)

# 测试所有模块导入
print("\n1️⃣ 测试模块导入...")
modules = [
    ("DataKioskAPI", "adapters.amazon.data_kiosk_api"),
    ("SupplySourcesAPI", "adapters.amazon.supply_sources_api"),
    ("TokensAPI", "adapters.amazon.tokens_api"),
    ("SolicitationsAPI", "adapters.amazon.solicitations_api"),
    ("UploadsAPI", "adapters.amazon.uploads_api"),
]

results = []
for name, module_path in modules:
    try:
        module = __import__(module_path, fromlist=[name])
        cls = getattr(module, name)
        print(f"   ✅ {name} 导入成功")
        results.append((name, True, None))
    except Exception as e:
        print(f"   ❌ {name} 导入失败: {e}")
        results.append((name, False, str(e)))

# 测试类结构
print("\n2️⃣ 检查类结构...")

# DataKioskAPI 方法检查
try:
    from adapters.amazon.data_kiosk_api import DataKioskAPI
    methods = ['create_query', 'get_query', 'get_query_results', 
               'get_sales_by_asin', 'get_sales_by_date', 'wait_for_query_completion',
               'cancel_query']
    for method in methods:
        if hasattr(DataKioskAPI, method):
            print(f"   ✅ DataKioskAPI.{method}")
        else:
            print(f"   ❌ DataKioskAPI.{method} 缺失")
except Exception as e:
    print(f"   ❌ DataKioskAPI 检查失败: {e}")

# SupplySourcesAPI 方法检查
try:
    from adapters.amazon.supply_sources_api import SupplySourcesAPI
    methods = ['create_supply_source', 'update_supply_source', 'get_supply_source',
               'list_supply_sources', 'delete_supply_source', 'update_inventory_for_source']
    for method in methods:
        if hasattr(SupplySourcesAPI, method):
            print(f"   ✅ SupplySourcesAPI.{method}")
        else:
            print(f"   ❌ SupplySourcesAPI.{method} 缺失")
except Exception as e:
    print(f"   ❌ SupplySourcesAPI 检查失败: {e}")

# TokensAPI 方法检查
try:
    from adapters.amazon.tokens_api import TokensAPI
    methods = ['create_restricted_data_token', 'get_rdt_for_order_buyer_info',
               'get_rdt_for_order_address', 'get_order_with_pii', 'clear_cache', 'get_cache_status']
    for method in methods:
        if hasattr(TokensAPI, method):
            print(f"   ✅ TokensAPI.{method}")
        else:
            print(f"   ❌ TokensAPI.{method} 缺失")
except Exception as e:
    print(f"   ❌ TokensAPI 检查失败: {e}")

# SolicitationsAPI 方法检查
try:
    from adapters.amazon.solicitations_api import SolicitationsAPI
    methods = ['get_solicitation_actions_for_order', 'send_product_review_and_seller_feedback_solicitation',
               'can_solicit_order', 'solicit_order_if_eligible', 'batch_solicit_orders']
    for method in methods:
        if hasattr(SolicitationsAPI, method):
            print(f"   ✅ SolicitationsAPI.{method}")
        else:
            print(f"   ❌ SolicitationsAPI.{method} 缺失")
except Exception as e:
    print(f"   ❌ SolicitationsAPI 检查失败: {e}")

# UploadsAPI 方法检查
try:
    from adapters.amazon.uploads_api import UploadsAPI
    methods = ['create_upload_destination', 'upload_file', 'upload_file_complete',
               'calculate_md5', 'calculate_md5_from_string']
    for method in methods:
        if hasattr(UploadsAPI, method):
            print(f"   ✅ UploadsAPI.{method}")
        else:
            print(f"   ❌ UploadsAPI.{method} 缺失")
except Exception as e:
    print(f"   ❌ UploadsAPI 检查失败: {e}")

# 汇总
print("\n" + "=" * 70)
print("📊 测试结果汇总")
print("=" * 70)

success_count = sum(1 for _, status, _ in results if status)
fail_count = sum(1 for _, status, _ in results if not status)

for name, status, error in results:
    icon = "✅" if status else "❌"
    msg = "" if status else f" - {error}"
    print(f"   {icon} {name}{msg}")

print("-" * 70)
print(f"模块导入: {success_count} 成功, {fail_count} 失败")

if fail_count == 0:
    print("\n🎉 所有 v0.4.0 API 模块测试通过!")
    print("\n📋 新增功能:")
    print("   1. Data Kiosk API - GraphQL 销售数据查询")
    print("   2. Supply Sources API - 多地点库存管理")
    print("   3. Tokens API - 受限数据令牌 (PII访问)")
    print("   4. Solicitations API - 自动邀评")
    print("   5. Uploads API - 文件上传")
    print("\n💡 实际 API 调用测试需要 Amazon 凭证")
    sys.exit(0)
else:
    print(f"\n❌ {fail_count} 个模块失败")
    sys.exit(1)
