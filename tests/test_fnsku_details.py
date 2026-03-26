#!/usr/bin/env python3
"""
测试：获取 FNSKU B0DTK2TFJ5 的详细库存信息
"""
import asyncio
import sys
sys.path.insert(0, '/root/.openclaw/workspace/xuanji')

from datetime import datetime, timedelta
from adapters.amazon.sp_api import amazon_client


async def get_fnsku_details():
    """获取 FNSKU B0DTK2TFJ5 的详细库存信息"""
    print("🎯 获取 FNSKU B0DTK2TFJ5 库存详情")
    print("=" * 60)
    
    fnsku = "B0DTK2TFJ5"
    
    # 使用 GET_FBA_INVENTORY_PLANNING_DATA 报告
    print("\n📊 创建 FBA 库存计划报告...")
    
    try:
        # 创建报告
        report_response = await amazon_client.create_report(
            report_type="GET_FBA_INVENTORY_PLANNING_DATA",
            data_start_time=datetime.utcnow() - timedelta(days=30),
            data_end_time=datetime.utcnow()
        )
        
        report_id = report_response.get('reportId')
        print(f"   ✅ 报告创建成功: {report_id}")
        
        # 等待报告生成
        print(f"   ⏳ 等待报告生成...")
        for i in range(20):
            await asyncio.sleep(5)
            
            report = await amazon_client.get_report(report_id)
            status = report.get('processingStatus')
            
            if status == 'DONE':
                document_id = report.get('reportDocumentId')
                break
            elif status in ['FATAL', 'CANCELLED']:
                print(f"   ❌ 报告生成失败: {status}")
                return False
        
        # 下载报告
        print(f"   📥 下载报告...")
        content = await amazon_client.download_report(document_id)
        
        # 查找 FNSKU
        lines = content.split('\n')
        
        print(f"\n" + "=" * 60)
        print(f"📦 FNSKU {fnsku} 库存详情")
        print("=" * 60)
        
        # 找到标题行和数据行
        header_line = None
        data_lines = []
        
        for i, line in enumerate(lines):
            if i == 0:
                header_line = line.split('\t')
            elif fnsku in line:
                data_lines.append(line.split('\t'))
        
        if data_lines and header_line:
            for data in data_lines:
                print(f"\n   📋 库存记录:")
                
                # 创建字段映射
                for i, (key, value) in enumerate(zip(header_line, data)):
                    if i < len(key):  # 只显示有用的字段
                        key_clean = key.strip()
                        value_clean = value.strip()
                        
                        # 显示关键字段
                        if key_clean in [
                            'snapshot-date', 'sku', 'fnsku', 'asin', 'product-name',
                            'condition', 'available', 'your-price', 'currency',
                            'inv-age-0-to-90-days', 'inv-age-91-to-180-days',
                            'inv-age-181-to-270-days', 'inv-age-271-to-365-days',
                            'recommended-action'
                        ]:
                            print(f"      {key_clean}: {value_clean}")
        
        print(f"\n   ✅ 找到 {len(data_lines)} 条库存记录")
        
        # 提取关键信息
        for data in data_lines:
            if len(data) > 10:
                sku = data[1] if len(data) > 1 else 'N/A'
                available = data[6] if len(data) > 6 else 'N/A'
                price = data[20] if len(data) > 20 else 'N/A'
                
                print(f"\n   💡 核心信息:")
                print(f"      Seller SKU: {sku}")
                print(f"      FNSKU: {fnsku}")
                print(f"      可售数量: {available}")
                print(f"      价格: ${price}")
        
        return True
        
    except Exception as e:
        print(f"   ❌ 失败: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    result = asyncio.run(get_fnsku_details())
    sys.exit(0 if result else 1)
