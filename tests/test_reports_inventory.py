#!/usr/bin/env python3
"""
测试：使用 Reports API 获取 FBA 库存数据
作为 FBA Inventory API 的替代方案
"""
import asyncio
import sys
sys.path.insert(0, '/root/.openclaw/workspace/xuanji')

from datetime import datetime, timedelta
from adapters.amazon.sp_api import amazon_client


async def test_reports_inventory():
    """使用 Reports API 获取 FBA 库存"""
    print("🧪 Reports API - FBA 库存查询")
    print("=" * 60)
    print("作为 FBA Inventory API 的替代方案")
    print("=" * 60)
    
    # FBA 库存报告类型
    report_types = [
        ("GET_FBA_INVENTORY_PLANNING_DATA", "FBA库存计划数据"),
        ("GET_MERCHANT_LISTINGS_ALL_DATA", "所有商品列表"),
        ("GET_AFN_INVENTORY_DATA", "FBA网络库存"),
    ]
    
    for report_type, description in report_types:
        print(f"\n1️⃣ 尝试创建报告: {report_type}")
        print(f"   说明: {description}")
        
        try:
            # 创建报告
            report_response = await amazon_client.create_report(
                report_type=report_type,
                data_start_time=datetime.utcnow() - timedelta(days=30),
                data_end_time=datetime.utcnow()
            )
            
            report_id = report_response.get('reportId')
            print(f"   ✅ 报告创建成功: {report_id}")
            
            # 轮询报告状态
            print(f"   ⏳ 等待报告生成...")
            for i in range(20):  # 最多等待20次
                await asyncio.sleep(5)  # 每5秒检查一次
                
                report = await amazon_client.get_report(report_id)
                status = report.get('processingStatus')
                
                if status == 'DONE':
                    document_id = report.get('reportDocumentId')
                    print(f"   ✅ 报告已生成，文档ID: {document_id}")
                    
                    # 下载报告
                    print(f"   📥 下载报告...")
                    content = await amazon_client.download_report(document_id)
                    
                    # 显示报告内容前500字符
                    print(f"\n   📋 报告内容 (前500字符):")
                    print(f"   {content[:500]}...")
                    
                    # 查找 FNSKU
                    fnsku = "B0DTK2TFJ5"
                    if fnsku in content:
                        print(f"\n   🎯 找到 FNSKU '{fnsku}' 的库存信息！")
                        # 找到包含 FNSKU 的行
                        lines = content.split('\n')
                        for line in lines:
                            if fnsku in line:
                                print(f"   📦 {line}")
                    else:
                        print(f"\n   ⚠️  报告中未找到 FNSKU '{fnsku}'")
                    
                    break
                    
                elif status == 'FATAL':
                    print(f"   ❌ 报告生成失败")
                    break
                elif status == 'CANCELLED':
                    print(f"   ⚠️  报告被取消")
                    break
                else:
                    print(f"   ⏳ 状态: {status} (检查 {i+1}/20)")
            
        except Exception as e:
            print(f"   ❌ 失败: {e}")
            import traceback
            traceback.print_exc()
    
    print("\n" + "=" * 60)
    print("✅ Reports API 测试完成！")
    
    print("\n💡 总结:")
    print("   如果 FBA Inventory API 返回空，可以尝试:")
    print("   1. 使用 Reports API 获取库存报告")
    print("   2. 检查 Seller Central 中的应用权限")
    print("   3. 确认库存属于正确的 marketplace")
    print("   4. FNSKU 需要在 Seller Central 中对应到 sellerSku")
    
    return True


if __name__ == "__main__":
    result = asyncio.run(test_reports_inventory())
    sys.exit(0 if result else 1)
