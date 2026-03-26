#!/usr/bin/env python3
"""
Amazon SP-API 连接测试脚本 - 直接读取环境变量
"""
import asyncio
import os
import httpx

# 直接读取环境变量 - 使用占位符，实际使用时从环境变量读取
AMAZON_CLIENT_ID = os.environ.get("AMAZON_CLIENT_ID", "YOUR_CLIENT_ID")
AMAZON_CLIENT_SECRET = os.environ.get("AMAZON_CLIENT_SECRET", "YOUR_CLIENT_SECRET")
AMAZON_REFRESH_TOKEN = os.environ.get("AMAZON_REFRESH_TOKEN", "YOUR_REFRESH_TOKEN")


async def test_auth_detailed():
    """详细测试LWA认证"""
    print("🔍 Amazon SP-API 认证诊断")
    print("=" * 60)
    
    # 显示配置（脱敏）
    print("\n📋 当前配置:")
    print(f"   Client ID: {AMAZON_CLIENT_ID[:40]}...")
    print(f"   Client Secret: {AMAZON_CLIENT_SECRET[:40]}...")
    print(f"   Refresh Token: {AMAZON_REFRESH_TOKEN[:40]}...")
    
    # 测试认证
    print("\n🔐 测试 LWA Token 端点...")
    TOKEN_ENDPOINT = "https://api.amazon.com/auth/o2/token"
    
    data = {
        "grant_type": "refresh_token",
        "refresh_token": AMAZON_REFRESH_TOKEN,
        "client_id": AMAZON_CLIENT_ID,
        "client_secret": AMAZON_CLIENT_SECRET,
    }
    
    print(f"   请求URL: {TOKEN_ENDPOINT}")
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(TOKEN_ENDPOINT, data=data)
            print(f"   响应状态: {response.status_code}")
            
            if response.status_code == 200:
                resp_data = response.json()
                print(f"\n✅ 认证成功!")
                print(f"   Access Token: {resp_data.get('access_token', '')[:40]}...")
                print(f"   Token Type: {resp_data.get('token_type')}")
                print(f"   Expires In: {resp_data.get('expires_in')} 秒")
                return True
            else:
                print(f"\n❌ 认证失败: HTTP {response.status_code}")
                print(f"   响应内容: {response.text}")
                return False
                
    except Exception as e:
        print(f"\n❌ 请求异常: {e}")
        return False


if __name__ == "__main__":
    result = asyncio.run(test_auth_detailed())
    exit(0 if result else 1)
