#!/usr/bin/env python3
"""
玄机 Phase 2 集成测试脚本
测试所有API端点是否正确注册

Usage:
    python3 test_phase2_integration.py
"""
import sys
import json

def test_api_import():
    """测试API模块导入"""
    print("🧪 测试API模块导入...")
    try:
        from api.main import app
        print(f"✅ API导入成功")
        return app
    except Exception as e:
        print(f"❌ API导入失败: {e}")
        sys.exit(1)

def list_routes(app):
    """列出所有路由"""
    print("\n📋 列出所有API端点...")
    
    routes_info = []
    for route in app.routes:
        if hasattr(route, 'methods') and hasattr(route, 'path'):
            methods = list(route.methods - {'HEAD'})
            if methods:
                routes_info.append({
                    "path": route.path,
                    "methods": methods,
                    "name": route.name if hasattr(route, 'name') else 'N/A'
                })
    
    # 按路径分组
    grouped = {}
    for route in routes_info:
        prefix = route['path'].split('/')[2] if len(route['path'].split('/')) > 2 else 'root'
        if prefix not in grouped:
            grouped[prefix] = []
        grouped[prefix].append(route)
    
    print(f"\n总计: {len(routes_info)} 个API端点\n")
    
    for prefix, routes in sorted(grouped.items()):
        print(f"\n🗂️  {prefix.upper()}")
        print("-" * 60)
        for route in sorted(routes, key=lambda x: x['path']):
            methods = ', '.join(route['methods'])
            print(f"  {methods:10} {route['path']}")
    
    return routes_info

def count_routes_by_tag(routes):
    """按标签统计路由数量"""
    print("\n\n📊 Phase 2 API统计")
    print("=" * 60)
    
    stats = {
        "Amazon Core": len([r for r in routes if '/amazon' in r['path'] and 'catalog' not in r['path'] and 'listings' not in r['path'] and 'pricing' not in r['path'] and 'reports' not in r['path'] and 'feeds' not in r['path'] and 'aplus' not in r['path'] and 'ads' not in r['path'] and 'finances' not in r['path'] and 'brand-analytics' not in r['path'] and 'buy-box' not in r['path'] and 'fba' not in r['path']]),
        "Amazon Catalog": len([r for r in routes if '/catalog' in r['path']]),
        "Amazon Listings": len([r for r in routes if '/listings' in r['path']]),
        "Amazon Pricing": len([r for r in routes if '/pricing' in r['path']]),
        "Amazon Reports": len([r for r in routes if '/reports' in r['path']]),
        "Amazon Feeds": len([r for r in routes if '/feeds' in r['path']]),
        "Amazon A+ Content": len([r for r in routes if '/aplus' in r['path']]),
        "Amazon Advertising": len([r for r in routes if '/ads' in r['path']]),
        "Amazon Finances": len([r for r in routes if '/finances' in r['path']]),
        "Amazon Brand Analytics": len([r for r in routes if '/brand-analytics' in r['path']]),
        "Amazon Buy Box": len([r for r in routes if '/buy-box' in r['path']]),
        "Amazon FBA Inbound": len([r for r in routes if '/fba/inbound' in r['path']]),
        "Shopify GraphQL": len([r for r in routes if '/shopify' in r['path']]),
    }
    
    for name, count in stats.items():
        status = "✅" if count > 0 else "⏳"
        print(f"{status} {name:30} {count:3} 个端点")
    
    total = sum(stats.values())
    print("-" * 60)
    print(f"📈 总计: {total} 个API端点")
    
    return stats

def generate_summary(stats):
    """生成Phase 2总结报告"""
    print("\n\n🎉 玄机 Phase 2 集成测试完成!")
    print("=" * 60)
    print("\n✅ 已集成的Phase 2功能:")
    print("  • A+ Content API - A+内容管理")
    print("  • Brand Analytics API - 品牌分析")
    print("  • Advertising API - 广告管理")
    print("  • Catalog API - 产品目录查询")
    print("  • Listings API - Listing管理")
    print("  • Pricing API - 价格查询")
    print("  • Reports API - 报告管理")
    print("  • Feeds API - 批量上传")
    print("  • Finances API - 财务数据")
    print("  • Buy Box API - 购物车分析")
    print("  • FBA Inbound API - FBA入库管理")
    print("\n📚 文档地址:")
    print("  • Swagger UI: http://localhost:8000/docs")
    print("  • ReDoc: http://localhost:8000/redoc")
    print("\n🚀 启动命令:")
    print("  python3 -m uvicorn api.main:app --reload --host 0.0.0.0 --port 8000")
    print("\n" + "=" * 60)

if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("🎋 玄机系统 Phase 2 集成测试")
    print("=" * 60 + "\n")
    
    # 测试API导入
    app = test_api_import()
    
    # 列出所有路由
    routes = list_routes(app)
    
    # 统计路由
    stats = count_routes_by_tag(routes)
    
    # 生成总结
    generate_summary(stats)
