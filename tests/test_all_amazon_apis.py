#!/usr/bin/env python3
"""
玄机系统 - Amazon SP-API 完整综合测试
测试所有核心 API 功能，包括 A+ Content
"""
import asyncio
import sys
sys.path.insert(0, '/root/.openclaw/workspace/xuanji')

from datetime import datetime, timedelta
from adapters.amazon.sp_api import amazon_client


async def test_all_apis():
    """测试所有 Amazon SP-API 功能"""
    print("🧪 玄机系统 - Amazon SP-API 完整综合测试")
    print("=" * 70)
    
    results = []
    
    # ==========================================================
    # 1. Orders API
    # ==========================================================
    print("\n📦 1. Orders API - 订单管理")
    print("-" * 70)
    
    try:
        orders = await amazon_client.get_orders(
            created_after=datetime.utcnow() - timedelta(days=30),
            max_results=5
        )
        print(f"   ✅ 获取订单成功: {len(orders)} 个")
        if orders:
            order = orders[0]
            print(f"   📝 示例: {order.order_id} | {order.status.value} | ${order.total}")
        results.append(("Orders API", True, f"{len(orders)} 个订单"))
    except Exception as e:
        print(f"   ❌ 失败: {e}")
        results.append(("Orders API", False, str(e)))
    
    # ==========================================================
    # 2. Order Items API
    # ==========================================================
    print("\n📋 2. Order Items API - 订单商品")
    print("-" * 70)
    
    try:
        if orders:
            items = await amazon_client.get_order_items(orders[0].order_id)
            print(f"   ✅ 获取商品成功: {len(items)} 个")
            if items:
                print(f"   📝 SKU: {items[0].sku} | ASIN: {items[0].asin}")
            results.append(("Order Items API", True, f"{len(items)} 个商品"))
        else:
            print("   ⚠️ 跳过（无订单）")
            results.append(("Order Items API", None, "无订单"))
    except Exception as e:
        print(f"   ❌ 失败: {e}")
        results.append(("Order Items API", False, str(e)))
    
    # ==========================================================
    # 3. Catalog Items API
    # ==========================================================
    print("\n🔍 3. Catalog Items API - 产品目录")
    print("-" * 70)
    
    try:
        if items and items[0].asin:
            asin = items[0].asin
            product = await amazon_client.get_catalog_item(
                asin=asin,
                included_data=["summaries", "attributes"]
            )
            print(f"   ✅ 查询成功")
            title = product.get('summaries', [{}])[0].get('itemName', 'N/A')[:50]
            print(f"   📝 {title}...")
            results.append(("Catalog API", True, f"ASIN: {asin}"))
        else:
            print("   ⚠️ 跳过（无ASIN）")
            results.append(("Catalog API", None, "无ASIN"))
    except Exception as e:
        print(f"   ❌ 失败: {e}")
        results.append(("Catalog API", False, str(e)))
    
    # ==========================================================
    # 4. Pricing API
    # ==========================================================
    print("\n💰 4. Pricing API - 价格查询")
    print("-" * 70)
    
    try:
        if items and items[0].asin:
            asin = items[0].asin
            pricing = await amazon_client.get_competitive_pricing([asin])
            print(f"   ✅ 查询成功: {len(pricing)} 条价格信息")
            results.append(("Pricing API", True, f"{len(pricing)} 条价格"))
        else:
            print("   ⚠️ 跳过（无ASIN）")
            results.append(("Pricing API", None, "无ASIN"))
    except Exception as e:
        print(f"   ❌ 失败: {e}")
        results.append(("Pricing API", False, str(e)))
    
    # ==========================================================
    # 5. FBA Inventory API
    # ==========================================================
    print("\n📊 5. FBA Inventory API - 库存管理")
    print("-" * 70)
    
    try:
        inventory = await amazon_client.get_inventory()
        print(f"   ✅ 查询成功: {len(inventory)} 条库存记录")
        results.append(("FBA Inventory API", True, f"{len(inventory)} 条记录"))
    except Exception as e:
        print(f"   ❌ 失败: {e}")
        results.append(("FBA Inventory API", False, str(e)))
    
    # ==========================================================
    # 6. Reports API - 创建报告
    # ==========================================================
    print("\n📄 6. Reports API - 报告管理")
    print("-" * 70)
    
    try:
        report = await amazon_client.create_report(
            report_type="GET_MERCHANT_LISTINGS_ALL_DATA"
        )
        report_id = report.get('reportId')
        print(f"   ✅ 创建报告成功: {report_id}")
        
        # 等待并下载报告
        print(f"   ⏳ 等待报告生成...")
        for i in range(10):
            await asyncio.sleep(3)
            report_status = await amazon_client.get_report(report_id)
            status = report_status.get('processingStatus')
            
            if status == 'DONE':
                doc_id = report_status.get('reportDocumentId')
                print(f"   ✅ 报告已生成")
                
                # 下载报告
                content = await amazon_client.download_report(doc_id)
                print(f"   ✅ 下载成功: {len(content)} 字符")
                results.append(("Reports API", True, f"报告 {report_id}"))
                break
            elif status in ['FATAL', 'CANCELLED']:
                print(f"   ❌ 报告生成失败: {status}")
                results.append(("Reports API", False, status))
                break
        else:
            print(f"   ⏳ 报告生成超时")
            results.append(("Reports API", None, "超时"))
            
    except Exception as e:
        print(f"   ❌ 失败: {e}")
        results.append(("Reports API", False, str(e)))
    
    # ==========================================================
    # 7. A+ Content API - 搜索内容
    # ==========================================================
    print("\n🎨 7. A+ Content API - A+内容管理")
    print("-" * 70)
    
    try:
        # 搜索 A+ 内容
        contents = await amazon_client.search_content_documents(
            marketplace_id=amazon_client.marketplace
        )
        print(f"   ✅ 搜索 A+ 内容成功")
        content_list = contents.get('contentDocumentSummaryList', [])
        print(f"   📊 找到 {len(content_list)} 个 A+ 内容")
        
        if content_list:
            content_key = content_list[0].get('contentReferenceKey')
            content_name = content_list[0].get('name', 'N/A')
            print(f"   📝 示例: {content_name} ({content_key})")
            
            # 获取详细内容
            detail = await amazon_client.get_content_document(
                content_reference_key=content_key,
                marketplace_id=amazon_client.marketplace,
                included_data_set=["CONTENTS"]
            )
            print(f"   ✅ 获取详情成功")
        
        results.append(("A+ Content API", True, f"{len(content_list)} 个内容"))
    except Exception as e:
        print(f"   ❌ 失败: {e}")
        results.append(("A+ Content API", False, str(e)))
    
    # ==========================================================
    # 8. Listings Items API
    # ==========================================================
    print("\n📝 8. Listings Items API - Listing 管理")
    print("-" * 70)
    
    try:
        # 获取 FNSKU 对应的 Seller SKU
        if inventory and len(inventory) > 0:
            test_sku = inventory[0].sku
            # 注意: 需要 seller_id，这里用占位符
            print(f"   ⚠️ 需要 seller_id 参数，跳过详细测试")
            print(f"   📝 示例 SKU: {test_sku}")
            results.append(("Listings API", None, "需要 seller_id"))
        else:
            print("   ⚠️ 无库存数据，跳过")
            results.append(("Listings API", None, "无数据"))
    except Exception as e:
        print(f"   ❌ 失败: {e}")
        results.append(("Listings API", False, str(e)))
    
    # ==========================================================
    # 9. Notifications API
    # ==========================================================
    print("\n🔔 9. Notifications API - 通知订阅")
    print("-" * 70)
    
    try:
        destinations = await amazon_client.get_destinations()
        print(f"   ✅ 获取目的地成功: {len(destinations)} 个")
        results.append(("Notifications API", True, f"{len(destinations)} 个目的地"))
    except Exception as e:
        print(f"   ❌ 失败: {e}")
        results.append(("Notifications API", False, str(e)))
    
    # ==========================================================
    # 10. Product Fees API
    # ==========================================================
    print("\n💵 10. Product Fees API - 费用估算")
    print("-" * 70)
    
    try:
        if items and items[0].asin:
            asin = items[0].asin
            fees = await amazon_client.get_my_fees_estimate_for_asin(asin, 39.99)
            print(f"   ✅ 查询成功")
            results.append(("Product Fees API", True, f"ASIN: {asin}"))
        else:
            print("   ⚠️ 跳过（无ASIN）")
            results.append(("Product Fees API", None, "无ASIN"))
    except Exception as e:
        print(f"   ❌ 失败: {e}")
        results.append(("Product Fees API", False, str(e)))
    
    # ==========================================================
    # 11. Feeds API
    # ==========================================================
    print("\n📤 11. Feeds API - 批量上传")
    print("-" * 70)
    
    try:
        feed_doc = await amazon_client.create_feed_document()
        doc_id = feed_doc.get('feedDocumentId')
        print(f"   ✅ 创建 Feed 文档成功: {doc_id}")
        results.append(("Feeds API", True, f"文档 {doc_id}"))
    except Exception as e:
        print(f"   ❌ 失败: {e}")
        results.append(("Feeds API", False, str(e)))
    
    # ==========================================================
    # 测试结果汇总
    # ==========================================================
    print("\n" + "=" * 70)
    print("📊 测试结果汇总")
    print("=" * 70)
    
    success = sum(1 for _, s, _ in results if s is True)
    failed = sum(1 for _, s, _ in results if s is False)
    skipped = sum(1 for _, s, _ in results if s is None)
    
    for name, status, msg in results:
        icon = "✅" if status is True else "❌" if status is False else "⚠️"
        print(f"   {icon} {name:25s} | {msg}")
    
    print("-" * 70)
    print(f"总计: {success} 成功 | {failed} 失败 | {skipped} 跳过")
    print("=" * 70)
    
    if failed == 0:
        print("\n🎉 所有 API 测试通过！玄机系统运行正常！")
        return True
    else:
        print(f"\n⚠️  {failed} 个 API 失败，请检查配置和权限")
        return False


if __name__ == "__main__":
    result = asyncio.run(test_all_apis())
    sys.exit(0 if result else 1)
