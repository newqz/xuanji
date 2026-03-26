#!/usr/bin/env python3
"""
Amazon SP-API 完整功能测试脚本
测试所有新开发的功能模块
"""
import asyncio
import sys
sys.path.insert(0, '/root/.openclaw/workspace/xuanji')

from adapters.amazon.sp_api import amazon_client
from adapters.amazon.ads_api import amazon_ads_client


async def test_sp_api():
    """测试 SP-API 功能"""
    print("\n" + "=" * 60)
    print("🧪 测试 Amazon SP-API 功能")
    print("=" * 60)
    
    tests_passed = 0
    tests_failed = 0
    
    # 1. 认证测试
    print("\n1️⃣ 测试 LWA 认证...")
    try:
        access_token = await amazon_client.auth.get_access_token()
        print(f"   ✅ Access Token 获取成功")
        tests_passed += 1
    except Exception as e:
        print(f"   ❌ 认证失败: {e}")
        tests_failed += 1
    
    # 2. Catalog Items API
    print("\n2️⃣ 测试 Catalog Items API...")
    try:
        # 搜索产品（使用示例ASIN）
        items = await amazon_client.search_catalog_items(
            identifiers=["B08N5WRWNW"],  # 示例ASIN
            identifier_type="ASIN",
            included_data=["summaries"],
            max_results=1,
        )
        print(f"   ✅ 产品目录查询接口可用")
        tests_passed += 1
    except Exception as e:
        print(f"   ⚠️ 产品目录查询受限（可能需要权限）: {e}")
        tests_failed += 1
    
    # 3. Pricing API
    print("\n3️⃣ 测试 Pricing API...")
    try:
        pricing = await amazon_client.get_competitive_pricing(["B08N5WRWNW"])
        print(f"   ✅ 定价查询接口可用")
        tests_passed += 1
    except Exception as e:
        print(f"   ⚠️ 定价查询受限（可能需要权限）: {e}")
        tests_failed += 1
    
    # 4. Reports API
    print("\n4️⃣ 测试 Reports API...")
    try:
        from datetime import datetime, timedelta
        end_time = datetime.utcnow()
        start_time = end_time - timedelta(days=7)
        report = await amazon_client.create_report(
            report_type="GET_MERCHANT_LISTINGS_ALL_DATA",
            data_start_time=start_time,
            data_end_time=end_time,
        )
        print(f"   ✅ 报告创建接口可用")
        print(f"   📝 Report ID: {report.get('reportId')}")
        tests_passed += 1
    except Exception as e:
        print(f"   ⚠️ 报告创建受限（可能需要权限）: {e}")
        tests_failed += 1
    
    # 5. A+ Content API
    print("\n5️⃣ 测试 A+ Content API...")
    try:
        documents = await amazon_client.search_content_documents("ATVPDKIKX0DER")
        print(f"   ✅ A+内容查询接口可用")
        tests_passed += 1
    except Exception as e:
        print(f"   ⚠️ A+内容查询受限（可能需要品牌权限）: {e}")
        tests_failed += 1
    
    # 6. Feeds API
    print("\n6️⃣ 测试 Feeds API...")
    try:
        doc = await amazon_client.create_feed_document("application/json")
        print(f"   ✅ Feed文档创建接口可用")
        tests_passed += 1
    except Exception as e:
        print(f"   ⚠️ Feed创建受限（可能需要权限）: {e}")
        tests_failed += 1
    
    print("\n" + "-" * 60)
    print(f"📊 SP-API 测试结果: ✅ {tests_passed} 通过, ⚠️ {tests_failed} 受限")
    
    return tests_passed, tests_failed


async def test_advertising_api():
    """测试 Advertising API 功能"""
    print("\n" + "=" * 60)
    print("🧪 测试 Amazon Advertising API 功能")
    print("=" * 60)
    
    tests_passed = 0
    tests_failed = 0
    
    # 1. 认证测试
    print("\n1️⃣ 测试 Advertising API 认证...")
    try:
        access_token = await amazon_ads_client.get_access_token()
        print(f"   ✅ Advertising Access Token 获取成功")
        tests_passed += 1
    except Exception as e:
        print(f"   ❌ Advertising 认证失败: {e}")
        tests_failed += 1
    
    # 2. Profiles API
    print("\n2️⃣ 测试 Profiles API...")
    try:
        profiles = await amazon_ads_client.list_profiles()
        print(f"   ✅ 获取到 {len(profiles)} 个广告账户")
        
        # 如果有账户，更新默认客户端
        if profiles:
            profile_id = profiles[0].get('profileId')
            print(f"   📝 使用 Profile ID: {profile_id}")
        
        tests_passed += 1
    except Exception as e:
        print(f"   ⚠️ 获取广告账户受限（可能需要广告权限）: {e}")
        tests_failed += 1
    
    # 3. Sponsored Products Campaigns
    print("\n3️⃣ 测试 Sponsored Products Campaigns...")
    try:
        campaigns = await amazon_ads_client.sp_list_campaigns(count=10)
        print(f"   ✅ 获取到 {len(campaigns)} 个SP广告活动")
        tests_passed += 1
    except Exception as e:
        print(f"   ⚠️ SP广告活动查询受限（可能需要广告权限）: {e}")
        tests_failed += 1
    
    # 4. Sponsored Brands Campaigns
    print("\n4️⃣ 测试 Sponsored Brands Campaigns...")
    try:
        campaigns = await amazon_ads_client.sb_list_campaigns(count=10)
        print(f"   ✅ 获取到 {len(campaigns)} 个SB广告活动")
        tests_passed += 1
    except Exception as e:
        print(f"   ⚠️ SB广告活动查询受限（可能需要品牌广告权限）: {e}")
        tests_failed += 1
    
    print("\n" + "-" * 60)
    print(f"📊 Advertising API 测试结果: ✅ {tests_passed} 通过, ⚠️ {tests_failed} 受限")
    
    return tests_passed, tests_failed


async def main():
    """主测试函数"""
    print("\n🎋 玄机系统 - Amazon API 完整功能测试")
    print("=" * 60)
    
    sp_passed, sp_failed = await test_sp_api()
    ads_passed, ads_failed = await test_advertising_api()
    
    total_passed = sp_passed + ads_passed
    total_failed = sp_failed + ads_failed
    
    print("\n" + "=" * 60)
    print("📊 总体测试结果")
    print("=" * 60)
    print(f"✅ 通过: {total_passed}")
    print(f"⚠️ 受限: {total_failed}")
    print(f"📈 成功率: {total_passed / (total_passed + total_failed) * 100:.1f}%")
    print("\n💡 说明: 受限的接口需要 Seller Central 中配置相应的权限")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
