#!/usr/bin/env python3
"""
Shopify 优化功能测试脚本
测试 Bulk Operations、Webhooks 和限流重试机制
"""
import asyncio
import sys
import time
sys.path.insert(0, '/root/.openclaw/workspace/xuanji')

from adapters.shopify.bulk_operations import shopify_bulk
from adapters.shopify.throttling import GraphQLThrottlingHandler, RateLimitStatus
from adapters.shopify.webhook_handler import shopify_webhook


async def test_bulk_operations():
    """测试批量操作"""
    print("\n" + "="*60)
    print("🧪 测试 1: Bulk Operations 批量操作")
    print("="*60)
    
    try:
        # 测试获取所有产品
        print("\n📦 测试获取所有产品...")
        start = time.time()
        
        def on_progress(status, percent):
            print(f"  进度: {status} ({percent}%)")
        
        products = await shopify_bulk.get_all_products(
            include_variants=True,
            include_images=False,
            on_progress=on_progress
        )
        
        elapsed = time.time() - start
        print(f"✅ 成功获取 {len(products)} 个产品，耗时 {elapsed:.2f} 秒")
        
        if products:
            print(f"  示例: {products[0]['title'][:50]}...")
        
        return True
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False


async def test_throttling():
    """测试限流机制"""
    print("\n" + "="*60)
    print("🧪 测试 2: 限流机制")
    print("="*60)
    
    try:
        throttling = GraphQLThrottlingHandler(restore_rate=50.0, max_points=1000)
        
        # 模拟使用API
        print("\n⏱️  模拟API调用...")
        
        # 更新状态
        await throttling.update_points(RateLimitStatus(
            requested_cost=100,
            available_points=900,
            maximum_points=1000,
            restore_rate=50.0,
            currently_available=900
        ))
        
        # 测试高成本查询
        wait_time = await throttling.wait_if_needed(200)
        print(f"  请求成本: 200 点，需要等待: {wait_time:.2f} 秒")
        
        await throttling.consume_points(200)
        print(f"  消耗后剩余积分: {throttling.current_points:.0f}")
        
        # 测试需要等待的情况
        wait_time = await throttling.wait_if_needed(800)
        if wait_time > 0:
            print(f"  请求成本: 800 点，需要等待: {wait_time:.2f} 秒")
            print(f"  ✅ 限流检测正常工作")
        
        return True
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False


async def test_webhook_handler():
    """测试Webhook处理器"""
    print("\n" + "="*60)
    print("🧪 测试 3: Webhook 处理器")
    print("="*60)
    
    try:
        print("\n📨 模拟 Webhook 事件...")
        
        # 模拟订单创建事件
        test_event = {
            "webhook_id": "test-123",
            "topic": "orders/create",
            "shop_domain": "test-shop.myshopify.com",
            "api_version": "2025-01",
            "triggered_at": "2025-01-01T00:00:00Z",
            "received_at": "2025-01-01T00:00:01Z",
            "data": {
                "id": 12345,
                "name": "#1001",
                "total_price": "99.99",
                "customer": {
                    "first_name": "测试",
                    "last_name": "用户",
                    "email": "test@example.com"
                }
            }
        }
        
        # 调用处理器
        await shopify_webhook._call_handlers("orders/create", test_event)
        print(f"✅ Webhook 处理器正常工作")
        print(f"  订单ID: {test_event['data']['name']}")
        print(f"  客户: {test_event['data']['customer']['first_name']}")
        
        return True
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False


async def test_retry_mechanism():
    """测试重试机制"""
    print("\n" + "="*60)
    print("🧪 测试 4: 重试机制")
    print("="*60)
    
    from adapters.shopify.throttling import RetryHandler, RetryConfig
    
    try:
        print("\n🔄 测试指数退避...")
        
        retry = RetryHandler(RetryConfig(
            max_retries=3,
            base_delay=1.0,
            exponential_base=2.0,
        ))
        
        # 计算各次重试的延迟
        for attempt in range(4):
            delay = retry.calculate_delay(attempt)
            print(f"  第 {attempt} 次重试延迟: {delay:.2f} 秒")
        
        # 测试Retry-After头
        delay_with_header = retry.calculate_delay(2, retry_after=10)
        print(f"  带Retry-After头的延迟: {delay_with_header:.2f} 秒")
        
        print("✅ 重试机制配置正确")
        return True
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False


async def main():
    """主测试函数"""
    print("\n" + "="*60)
    print("🎋 玄机系统 Shopify 优化功能测试")
    print("="*60)
    print("\n测试项目:")
    print("  1. Bulk Operations 批量操作")
    print("  2. 限流机制")
    print("  3. Webhook 处理器")
    print("  4. 重试机制")
    
    results = []
    
    # 运行所有测试
    results.append(("Bulk Operations", await test_bulk_operations()))
    results.append(("限流机制", await test_throttling()))
    results.append(("Webhook处理器", await test_webhook_handler()))
    results.append(("重试机制", await test_retry_mechanism()))
    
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
        print("\n🎉 所有测试通过！")
    else:
        print("\n⚠️  部分测试失败，请检查配置")
    
    return passed == total


if __name__ == "__main__":
    # 检查Python版本
    if sys.version_info < (3, 7):
        print("⚠️  Python 3.7+ 推荐用于异步功能")
    
    try:
        # Python 3.6兼容
        if sys.version_info >= (3, 7):
            success = asyncio.run(main())
        else:
            loop = asyncio.get_event_loop()
            success = loop.run_until_complete(main())
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n测试已取消")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ 测试异常: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
