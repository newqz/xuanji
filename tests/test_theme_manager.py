#!/usr/bin/env python3
"""
主题管理API测试脚本
验证新开发的Shopify主题管理功能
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


def test_themes_api():
    """测试主题管理API"""
    print("\n" + "="*60)
    print("🧪 测试主题管理API")
    print("="*60)
    
    results = []
    
    # 1. 获取主题列表
    print("\n📋 测试: 获取主题列表")
    result = api_request("GET", "/v1/shopify/themes")
    if result.get("success"):
        themes = result.get("data", {}).get("themes", [])
        print(f"   ✅ 成功，找到 {len(themes)} 个主题")
        if themes:
            main = result.get("data", {}).get("main_theme")
            if main:
                print(f"   📌 当前主题: {main.get('name')} (ID: {main.get('id')})")
        results.append(("获取主题列表", True))
    else:
        print(f"   ❌ 失败: {result.get('error', '未知错误')}")
        results.append(("获取主题列表", False))
    
    # 2. 获取当前主题
    print("\n📌 测试: 获取当前主题")
    result = api_request("GET", "/v1/shopify/themes/main/current")
    if result.get("success"):
        theme = result.get("data", {})
        theme_id = theme.get("id")
        print(f"   ✅ 成功: {theme.get('name')} (ID: {theme_id})")
        results.append(("获取当前主题", True))
        
        # 3. 获取主题文件 (使用当前主题ID)
        print("\n📁 测试: 获取主题文件列表")
        result = api_request("GET", f"/v1/shopify/themes/{theme_id}/files")
        if result.get("success"):
            files = result.get("data", {}).get("all_files", [])
            by_type = result.get("data", {}).get("by_type", {})
            print(f"   ✅ 成功，找到 {len(files)} 个文件")
            print(f"   📊 模板: {len(by_type.get('templates', []))} 个")
            print(f"   📊 区块: {len(by_type.get('sections', []))} 个")
            print(f"   📊 资源: {len(by_type.get('assets', []))} 个")
            results.append(("获取主题文件", True))
            
            # 4. 获取主页模板
            print("\n🏠 测试: 获取主页模板")
            result = api_request("GET", f"/v1/shopify/themes/{theme_id}/homepage")
            if result.get("success"):
                data = result.get("data", {})
                sections = data.get("sections_count", 0)
                print(f"   ✅ 成功，主页包含 {sections} 个区块")
                results.append(("获取主页模板", True))
            else:
                print(f"   ⚠️  {result.get('message', '无法获取主页')}")
                results.append(("获取主页模板", False))
            
            # 5. 一键备份 (重要功能)
            print("\n💾 测试: 一键备份并编辑")
            result = api_request("POST", "/v1/shopify/homepage/backup-and-edit")
            if result.get("success"):
                backup = result.get("data", {}).get("backup_theme", {})
                print(f"   ✅ 备份成功: {backup.get('name')}")
                print(f"   🆔 备份ID: {backup.get('id')}")
                results.append(("一键备份", True))
            else:
                print(f"   ⚠️  {result.get('message', '备份失败')}")
                results.append(("一键备份", False))
        else:
            print(f"   ❌ 失败: {result.get('error', '未知错误')}")
            results.append(("获取主题文件", False))
    else:
        print(f"   ❌ 失败: {result.get('error', '未知错误')}")
        results.append(("获取当前主题", False))
    
    return results


def main():
    """主函数"""
    print("\n" + "="*60)
    print("🎋 玄机系统 - 主题管理API测试")
    print("="*60)
    
    proc = None
    try:
        proc = start_xuanji()
        results = test_themes_api()
        
        # 汇总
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
            print("\n🎉 所有测试通过！主题管理API工作正常")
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
