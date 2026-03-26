#!/usr/bin/env python3
"""
Amazon SP-API 连接测试脚本 - 详细诊断版
"""
import asyncio
import sys
sys.path.insert(0, '/root/.openclaw/workspace/xuanji')

import httpx
from config.settings import settings


async def test_auth_detailed():
    """详细测试LWA认证"""
    print("🔍 Amazon SP-API 认证诊断")
    print("=" * 60)
    
    # 显示配置（脱敏）
    print("\n📋 当前配置:")
    print(f"   Client ID: {settings.AMAZON_CLIENT_ID[:30]}..." if settings.AMAZON_CLIENT_ID else "   ❌ Client ID 未设置")
    print(f"   Client Secret: {'*' * 20}..." if settings.AMAZON_CLIENT_SECRET else "   ❌ Client Secret 未设置")
    print(f"   Refresh Token: {settings.AMAZON_REFRESH_TOKEN[:30]}..." if settings.AMAZON_REFRESH_TOKEN else "   ❌ Refresh Token 未设置")
    
    if not all([settings.AMAZON_CLIENT_ID, settings.AMAZON_CLIENT_SECRET, settings.AMAZON_REFRESH_TOKEN]):
        print("\n❌ 配置不完整，请检查 .env 文件")
        return False
    
    # 测试认证
    print("\n🔐 测试 LWA Token 端点...")
    TOKEN_ENDPOINT = "https://api.amazon.com/auth/o2/token"
    
    data = {
        "grant_type": "refresh_token",
        "refresh_token": settings.AMAZON_REFRESH_TOKEN,
        "client_id": settings.AMAZON_CLIENT_ID,
        "client_secret": settings.AMAZON_CLIENT_SECRET,
    }
    
    print(f"   请求URL: {TOKEN_ENDPOINT}")
    print(f"   请求数据: grant_type={data['grant_type']}, refresh_token={data['refresh_token'][:20]}..., client_id={data['client_id'][:20]}...")
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(TOKEN_ENDPOINT, data=data)
            print(f"   响应状态: {response.status_code}")
            print(f"   响应内容: {response.text}")
            
            if response.status_code == 200:
                resp_data = response.json()
                print(f"\n✅ 认证成功!")
                print(f"   Access Token: {resp_data.get('access_token', '')[:30]}...")
                print(f"   Token Type: {resp_data.get('token_type')}")
                print(f"   Expires In: {resp_data.get('expires_in')} 秒")
                return True
            else:
                print(f"\n❌ 认证失败: HTTP {response.status_code}")
                try:
                    error_data = response.json()
                    print(f"   错误详情: {error_data}")
                except:
                    print(f"   响应内容: {response.text}")
                return False
                
    except Exception as e:
        print(f"\n❌ 请求异常: {e}")
        return False


if __name__ == "__main__":
    result = asyncio.run(test_auth_detailed())
    sys.exit(0 if result else 1)
