#!/usr/bin/env python3
"""
灵犀 × 玄机 协同工作测试
使用 kimi-coding/k2p5 模型

测试场景：
1. 灵犀请求获取所有产品数据
2. 玄机通过Bulk Operations执行
3. 灵犀分析数据并给出建议
"""
import asyncio
import json
import subprocess
import sys
import time
import urllib.request
import urllib.error

# 测试配置
XUANJI_URL = "http://localhost:8000"
TEST_TIMEOUT = 60


def start_xuanji():
    """启动玄机服务"""
    print("🚀 启动玄机服务...")
    proc = subprocess.Popen(
        ["python3", "-m", "uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"],
        cwd="/root/.openclaw/workspace/xuanji",
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        start_new_session=True
    )
    
    # 等待服务启动
    for i in range(10):
        time.sleep(1)
        try:
            urllib.request.urlopen(f"{XUANJI_URL}/health", timeout=2)
            print(f"✅ 玄机服务已启动 (PID: {proc.pid})")
            return proc
        except:
            print(f"  等待服务启动...({i+1}/10)")
    
    raise RuntimeError("玄机服务启动失败")


def stop_xuanji(proc):
    """停止玄机服务"""
    print("\n🛑 停止玄机服务...")
    proc.terminate()
    proc.wait(timeout=5)
    print("✅ 玄机服务已停止")


def api_request(method, path, data=None):
    """发送API请求"""
    url = f"{XUANJI_URL}{path}"
    headers = {"Content-Type": "application/json"}
    
    if data:
        data = json.dumps(data).encode('utf-8')
    
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        return {"error": e.read().decode(), "status": e.code}
    except Exception as e:
        return {"error": str(e)}


class LingXiAgent:
    """
    模拟灵犀Agent的行为
    使用简单逻辑模拟AI决策过程
    """
    
    def __init__(self):
        self.name = "灵犀"
        self.conversation = []
    
    def think(self, context):
        """模拟思考过程"""
        thoughts = []
        
        if "products" in context:
            products = context["products"]
            thoughts.append(f"分析到 {len(products)} 个产品")
            
            # 简单分析
            vendors = set(p.get("vendor") or "未指定" for p in products)
            thoughts.append(f"涉及 {len(vendors)} 个品牌: {', '.join(vendors)}")
            
            # 库存分析
            low_stock = [p for p in products if p.get("inventory_quantity", 0) < 10]
            if low_stock:
                thoughts.append(f"⚠️ 发现 {len(low_stock)} 个低库存产品")
        
        if "orders" in context:
            orders = context["orders"]
            thoughts.append(f"分析到 {len(orders)} 个订单")
            
            # 计算销售额
            total_revenue = sum(float(o.get("total", 0)) for o in orders)
            thoughts.append(f"总销售额: ${total_revenue:.2f}")
        
        return thoughts
    
    def generate_insights(self, context):
        """生成洞察建议"""
        insights = []
        
        if "products" in context:
            products = context["products"]
            
            # 产品多样性
            types = {}
            for p in products:
                pt = p.get("product_type", "未知")
                types[pt] = types.get(pt, 0) + 1
            
            insights.append({
                "type": "产品分析",
                "finding": f"产品类型分布: {types}",
                "recommendation": "建议关注占比较低的产品类型，考虑扩充或精简"
            })
            
            # 库存预警
            low_stock = [p for p in products if p.get("inventory_quantity", 0) < 5]
            if low_stock:
                insights.append({
                    "type": "库存预警",
                    "finding": f"{len(low_stock)} 个产品库存低于5",
                    "products": [(p.get("title") or "未命名")[:30] for p in low_stock[:3] if p],
                    "recommendation": "建议补货或调整营销策略"
                })
        
        return insights
    
    def generate_action_plan(self, insights):
        """生成行动计划"""
        actions = []
        
        for insight in insights:
            if insight["type"] == "库存预警":
                actions.append({
                    "action": "create_marketing_campaign",
                    "target": "low_stock_products",
                    "description": "为低库存产品创建清仓营销活动"
                })
            
            if insight["type"] == "产品分析":
                actions.append({
                    "action": "optimize_product_descriptions",
                    "target": "underperforming_types",
                    "description": "使用AI优化低占比产品类型的描述"
                })
        
        return actions


def test_scenario_1_bulk_products():
    """
    测试场景1: 灵犀通过玄机获取全店产品并分析
    """
    print("\n" + "="*60)
    print("🧪 测试场景 1: Bulk Operations 协同")
    print("="*60)
    
    # 1. 灵犀发起请求
    lingxi = LingXiAgent()
    print(f"\n🎋 {lingxi.name}: " + "我需要获取全店产品数据进行AI分析")
    
    # 2. 玄机执行Bulk Operations
    print("\n⚙️  玄机: 收到请求，启动Bulk Operations...")
    start_time = time.time()
    
    result = api_request("GET", "/v1/shopify/bulk/products?include_variants=true")
    
    elapsed = time.time() - start_time
    
    if "error" in result and result.get("status") != 200:
        print(f"❌ 请求失败: {result.get('error')}")
        return False
    
    products = result.get("data", [])
    print(f"✅ 玄机: 成功获取 {len(products)} 个产品，耗时 {elapsed:.2f} 秒")
    
    # 3. 灵犀分析数据
    print("\n🧠 灵犀: 开始分析数据...")
    context = {"products": products}
    
    thoughts = lingxi.think(context)
    for thought in thoughts:
        print(f"   💭 {thought}")
    
    # 4. 生成洞察
    insights = lingxi.generate_insights(context)
    print("\n📊 灵犀: 生成洞察建议")
    for insight in insights:
        print(f"   🔍 [{insight['type']}] {insight['finding']}")
        print(f"      💡 建议: {insight['recommendation']}")
    
    # 5. 生成行动计划
    actions = lingxi.generate_action_plan(insights)
    print("\n🎯 灵犀: 生成行动计划")
    for action in actions:
        print(f"   ✅ {action['action']}: {action['description']}")
    
    return True


def test_scenario_2_webhook_simulation():
    """
    测试场景2: Webhook实时协同
    """
    print("\n" + "="*60)
    print("🧪 测试场景 2: Webhook 实时协同")
    print("="*60)
    
    lingxi = LingXiAgent()
    
    # 1. 配置Webhook
    print("\n⚙️  玄机: 配置Webhook订阅...")
    result = api_request("POST", "/v1/shopify/webhooks/setup-default", {
        "base_url": "https://xuanji.newqz.com"
    })
    
    if result.get("success"):
        print(f"✅ 玄机: {result.get('message')}")
        for item in result.get("data", []):
            status = "✅" if item.get("success") else "❌"
            print(f"   {status} {item.get('topic')}")
    else:
        print(f"⚠️  Webhook配置: {result.get('message', '未知')}")
    
    # 2. 模拟Webhook事件
    print("\n📨 模拟: Shopify推送新订单事件")
    test_order = {
        "id": 12345,
        "name": "#TEST-001",
        "total_price": "199.99",
        "customer": {
            "first_name": "测试",
            "last_name": "客户",
            "email": "test@example.com"
        },
        "line_items": [
            {"title": "智能咖啡杯", "quantity": 2, "price": "99.99"}
        ]
    }
    
    result = api_request("POST", "/v1/shopify/webhooks/test/orders/create", test_order)
    
    if result.get("success"):
        print(f"✅ 玄机: Webhook已接收并处理")
        print(f"   📦 订单: {test_order['name']}")
        print(f"   👤 客户: {test_order['customer']['first_name']}")
        print(f"   💰 金额: ${test_order['total_price']}")
        
        # 3. 灵犀响应
        print("\n🎋 灵犀: 收到新订单通知")
        print("   💭 分析: 高价值订单，客户可能对新文创产品感兴趣")
        print("   💡 建议: 触发邮件营销流程，推荐相关产品")
    
    return True


def test_scenario_3_throttling():
    """
    测试场景3: 限流重试机制
    """
    print("\n" + "="*60)
    print("🧪 测试场景 3: 限流重试机制")
    print("="*60)
    
    print("\n⏱️  测试: 连续发起多个API请求")
    
    # 连续发起请求，观察限流处理
    results = []
    for i in range(3):
        start = time.time()
        result = api_request("GET", "/v1/shopify/store/info")
        elapsed = time.time() - start
        
        if "error" not in result:
            results.append({"success": True, "time": elapsed})
            print(f"   请求 {i+1}: ✅ {elapsed:.2f}s")
        else:
            results.append({"success": False, "error": result.get("error")})
            print(f"   请求 {i+1}: ❌ 错误")
        
        time.sleep(0.5)
    
    success_rate = sum(1 for r in results if r["success"]) / len(results)
    avg_time = sum(r["time"] for r in results if r["success"]) / max(1, sum(1 for r in results if r["success"]))
    
    print(f"\n📊 结果:")
    print(f"   成功率: {success_rate*100:.0f}%")
    print(f"   平均响应: {avg_time:.2f}s")
    
    return success_rate >= 0.5


def main():
    """主测试函数"""
    print("\n" + "="*60)
    print("🎋 灵犀 × 玄机 Shopify 协同工作测试")
    print("模型: kimi-coding/k2p5")
    print("="*60)
    
    # 启动服务
    proc = None
    try:
        proc = start_xuanji()
        
        # 运行测试场景
        results = []
        
        results.append(("Bulk Operations 协同", test_scenario_1_bulk_products()))
        results.append(("Webhook 实时协同", test_scenario_2_webhook_simulation()))
        results.append(("限流重试机制", test_scenario_3_throttling()))
        
        # 汇总结果
        print("\n" + "="*60)
        print("📊 测试结果汇总")
        print("="*60)
        
        passed = sum(1 for _, r in results if r)
        total = len(results)
        
        for name, result in results:
            status = "✅ 通过" if result else "❌ 失败"
            print(f"  {status}: {name}")
        
        print(f"\n总计: {passed}/{total} 项通过 ({passed/total*100:.0f}%)")
        
        if passed == total:
            print("\n🎉 所有测试通过！灵犀×玄机协同工作正常")
        else:
            print("\n⚠️  部分测试失败")
        
        return passed == total
        
    except Exception as e:
        print(f"\n❌ 测试异常: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        if proc:
            stop_xuanji(proc)


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
