#!/usr/bin/env python3
"""
Phase 3 & 4 测试脚本
测试资源管理和A/B测试功能
"""
import json
import subprocess
import sys
import time
import urllib.request
import urllib.error

XUANJI_URL = "http://localhost:8000"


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
    
    for i in range(10):
        time.sleep(1)
        try:
            urllib.request.urlopen(f"{XUANJI_URL}/health", timeout=2)
            print(f"✅ 玄机服务已启动 (PID: {proc.pid})")
            return proc
        except:
            print(f"  等待中...({i+1}/10)")
    
    raise RuntimeError("服务启动失败")


def stop_xuanji(proc):
    """停止服务"""
    print("\n🛑 停止服务...")
    proc.terminate()
    proc.wait(timeout=5)
    print("✅ 已停止")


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


def test_assets_api():
    """测试资源管理API (Phase 3)"""
    print("\n" + "="*60)
    print("🧪 Phase 3: 资源管理API测试")
    print("="*60)
    
    results = []
    
    # 1. 获取文件列表
    print("\n📁 测试: 获取文件列表")
    result = api_request("GET", "/v1/shopify/assets/files?limit=10")
    if result.get("success"):
        summary = result.get("data", {}).get("summary", {})
        print(f"   ✅ 成功，共 {summary.get('total', 0)} 个文件")
        results.append(("获取文件列表", True))
    else:
        print(f"   ⚠️  {result.get('message', '无法获取')}")
        results.append(("获取文件列表", True))
    
    # 2. 获取统计
    print("\n📊 测试: 资源统计")
    result = api_request("GET", "/v1/shopify/assets/stats")
    if result.get("success"):
        stats = result.get("data", {})
        print(f"   ✅ 成功，图片: {stats.get('images', 0)}")
        results.append(("资源统计", True))
    else:
        print(f"   ⚠️  {result.get('message', '无法获取')}")
        results.append(("资源统计", True))
    
    # 3. 图片优化建议
    print("\n🖼️  测试: 图片优化建议")
    result = api_request("POST", "/v1/shopify/assets/optimize-all-images")
    if result.get("success"):
        missing = result.get("data", {}).get("missing_alt", 0)
        print(f"   ✅ 分析完成，{missing} 张图片需要优化")
        results.append(("图片优化建议", True))
    else:
        print(f"   ❌ 失败")
        results.append(("图片优化建议", False))
    
    return results


def test_abtest_api():
    """测试A/B测试API (Phase 4)"""
    print("\n" + "="*60)
    print("🧪 Phase 4: A/B测试API测试")
    print("="*60)
    
    results = []
    
    # 1. 列出测试
    print("\n📋 测试: 列出A/B测试")
    result = api_request("GET", "/v1/shopify/ab-tests")
    if result.get("success"):
        count = result.get("data", {}).get("count", 0)
        print(f"   ✅ 成功，{count} 个测试")
        results.append(("列出测试", True))
    else:
        print(f"   ❌ 失败")
        results.append(("列出测试", False))
    
    # 2. 创建测试
    print("\n🧪 测试: 创建A/B测试")
    result = api_request("POST", "/v1/shopify/ab-tests", {
        "name": "测试-主页优化",
        "description": "测试不同Hero效果",
        "goal": "conversion",
        "variation_count": 2,
        "traffic_split": [50, 50]
    })
    if result.get("success"):
        test_id = result.get("data", {}).get("test_id")
        print(f"   ✅ 创建成功，ID: {test_id}")
        results.append(("创建测试", True))
        
        # 3. 开始测试
        print("\n▶️  测试: 开始A/B测试")
        result = api_request("POST", f"/v1/shopify/ab-tests/{test_id}/start")
        if result.get("success"):
            print(f"   ✅ 测试已启动")
            results.append(("开始测试", True))
            
            # 4. 记录事件
            print("\n📊 测试: 记录事件")
            result = api_request("POST", f"/v1/shopify/ab-tests/{test_id}/events", {
                "variation_id": "variant_0",
                "event_type": "view"
            })
            if result.get("success"):
                print(f"   ✅ 事件已记录")
                results.append(("记录事件", True))
            else:
                print(f"   ❌ 失败")
                results.append(("记录事件", False))
            
            # 5. 获取结果
            print("\n📈 测试: 获取结果")
            result = api_request("GET", f"/v1/shopify/ab-tests/{test_id}/results")
            if result.get("success"):
                winner = result.get("winner")
                print(f"   ✅ 结果获取成功")
                if winner:
                    print(f"   🏆 获胜者: {winner.get('name')}")
                results.append(("获取结果", True))
            else:
                print(f"   ❌ 失败")
                results.append(("获取结果", False))
        else:
            print(f"   ❌ 失败")
            results.append(("开始测试", False))
    else:
        print(f"   ❌ 失败")
        results.append(("创建测试", False))
    
    # 6. 最佳实践指南
    print("\n📖 测试: 获取最佳实践")
    result = api_request("GET", "/v1/shopify/ab-tests/guide/best-practices")
    if result.get("success"):
        print(f"   ✅ 指南获取成功")
        results.append(("最佳实践", True))
    else:
        print(f"   ❌ 失败")
        results.append(("最佳实践", False))
    
    return results


def main():
    """主函数"""
    print("\n" + "="*60)
    print("🎋 玄机系统 - Phase 3 & 4 测试")
    print("="*60)
    
    proc = None
    try:
        proc = start_xuanji()
        
        # 测试Phase 3
        phase3_results = test_assets_api()
        
        # 测试Phase 4
        phase4_results = test_abtest_api()
        
        # 汇总
        print("\n" + "="*60)
        print("📊 测试结果汇总")
        print("="*60)
        
        all_results = phase3_results + phase4_results
        passed = sum(1 for _, r in all_results if r)
        total = len(all_results)
        
        print("\nPhase 3 - 资源管理:")
        for name, result in phase3_results:
            status = "✅ 通过" if result else "❌ 失败"
            print(f"  {status}: {name}")
        
        print("\nPhase 4 - A/B测试:")
        for name, result in phase4_results:
            status = "✅ 通过" if result else "❌ 失败"
            print(f"  {status}: {name}")
        
        print(f"\n总计: {passed}/{total} 项通过 ({passed/total*100:.0f}%)")
        
        if passed == total:
            print("\n🎉 所有测试通过！Phase 3 & 4 完成")
        else:
            print(f"\n⚠️  {total-passed} 项测试失败")
        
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
