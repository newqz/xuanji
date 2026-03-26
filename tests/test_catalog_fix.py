#!/usr/bin/env python3
"""
测试：Catalog API 数据解析修复测试
"""
import asyncio
import sys
sys.path.insert(0, '/root/.openclaw/workspace/xuanji')

from adapters.amazon.sp_api import amazon_client


async def test_catalog_api():
    """测试 Catalog API 并解析返回数据"""
    print("🧪 Catalog API 数据解析测试")
    print("=" * 60)
    
    # ASIN from previous test
    asin = "B08597J4L9"
    
    print(f"\n1️⃣ 查询 ASIN: {asin}")
    try:
        product = await amazon_client.get_catalog_item(
            asin=asin,
            included_data=["summaries", "attributes", "images"]
        )
        
        print(f"   ✅ 查询成功")
        print(f"\n   📋 原始数据结构:")
        print(f"      类型: {type(product)}")
        print(f"      键: {list(product.keys()) if isinstance(product, dict) else 'N/A'}")
        
        # 解析数据
        print(f"\n   📋 解析数据:")
        
        # summaries 可能是列表
        summaries = product.get('summaries') if isinstance(product, dict) else None
        if summaries:
            if isinstance(summaries, list) and len(summaries) > 0:
                summary = summaries[0]
                print(f"      标题: {summary.get('itemName', 'N/A')[:60]}...")
                print(f"      品牌: {summary.get('brand', 'N/A')}")
                print(f"      分类: {summary.get('browseClassification', {}).get('displayName', 'N/A')}")
            elif isinstance(summaries, dict):
                print(f"      标题: {summaries.get('itemName', 'N/A')[:60]}...")
        
        # attributes
        attributes = product.get('attributes') if isinstance(product, dict) else None
        if attributes:
            if isinstance(attributes, dict):
                brand = attributes.get('brand')
                if isinstance(brand, list) and len(brand) > 0:
                    print(f"      品牌(属性): {brand[0].get('value', 'N/A')}")
                elif isinstance(brand, dict):
                    print(f"      品牌(属性): {brand.get('value', 'N/A')}")
        
        # images
        images = product.get('images') if isinstance(product, dict) else None
        if images:
            print(f"      图片数据: 存在")
        
        print(f"\n   ✅ Catalog API 测试成功！")
        return True
        
    except Exception as e:
        print(f"   ❌ 失败: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    result = asyncio.run(test_catalog_api())
    sys.exit(0 if result else 1)
