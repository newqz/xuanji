"""
Amazon Advertising API 适配器
独立于 SP-API 的广告系统

文档: https://advertising.amazon.com/API/docs
注意: Advertising API 使用不同的认证端点和权限
"""
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional
from enum import Enum

import httpx

from config.settings import settings


class AmazonAdsRegion(str, Enum):
    """Amazon Ads API 区域"""
    NA = "na"      # 北美
    EU = "eu"      # 欧洲
    FE = "fe"      # 远东
    SANDBOX = "sandbox"  # 沙盒环境


class AmazonAdsAPI:
    """
    Amazon Advertising API 客户端
    
    支持的 API:
    - Sponsored Products (SP)
    - Sponsored Brands (SB)
    - Sponsored Display (SD)
    - DSP (Demand Side Platform)
    
    注意: Advertising API 需要单独申请权限
    """
    
    # Advertising API 端点
    ENDPOINTS = {
        "na": "https://advertising-api.amazon.com",
        "eu": "https://advertising-api-eu.amazon.com",
        "fe": "https://advertising-api-fe.amazon.com",
        "sandbox": "https://advertising-api-test.amazon.com",
    }
    
    # 授权端点（与 SP-API 相同）
    TOKEN_ENDPOINT = "https://api.amazon.com/auth/o2/token"
    
    def __init__(self, region: str = "na", profile_id: Optional[str] = None):
        self.region = region
        self.profile_id = profile_id
        self.base_url = self.ENDPOINTS.get(region, self.ENDPOINTS["na"])
        
        # 使用与 SP-API 相同的凭证
        self.client_id = settings.AMAZON_CLIENT_ID
        self.client_secret = settings.AMAZON_CLIENT_SECRET
        self.refresh_token = settings.AMAZON_REFRESH_TOKEN
        
        self._access_token: Optional[str] = None
        self._token_expires: Optional[datetime] = None
    
    async def get_access_token(self) -> str:
        """获取访问令牌（带缓存）"""
        if self._access_token and self._token_expires and datetime.utcnow() < self._token_expires:
            return self._access_token
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                self.TOKEN_ENDPOINT,
                data={
                    "grant_type": "refresh_token",
                    "refresh_token": self.refresh_token,
                    "client_id": self.client_id,
                    "client_secret": self.client_secret,
                    "scope": "advertising::campaign_management",
                },
            )
            response.raise_for_status()
            data = response.json()
            
            self._access_token = data["access_token"]
            expires_in = data.get("expires_in", 3600)
            self._token_expires = datetime.utcnow() + timedelta(seconds=expires_in - 300)
            
            return self._access_token
    
    async def _get_headers(self) -> Dict[str, str]:
        """获取请求头"""
        access_token = await self.get_access_token()
        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json",
            "Amazon-Advertising-API-ClientId": self.client_id,
        }
        
        # 如果设置了 Profile ID，添加到请求头
        if self.profile_id:
            headers["Amazon-Advertising-API-Scope"] = self.profile_id
        
        return headers
    
    # ==========================================================
    # Profiles API - 广告账户管理
    # ==========================================================
    
    async def list_profiles(self) -> List[Dict[str, Any]]:
        """
        获取可用的广告账户列表
        
        返回当前卖家可访问的所有广告账户（Profile）
        """
        headers = await self._get_headers()
        # 获取token时不需要profile_id，所以临时移除
        headers.pop("Amazon-Advertising-API-Scope", None)
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/v2/profiles",
                headers=headers,
            )
            response.raise_for_status()
            return response.json()
    
    async def get_profile(self, profile_id: str) -> Dict[str, Any]:
        """获取指定广告账户详情"""
        headers = await self._get_headers()
        headers.pop("Amazon-Advertising-API-Scope", None)
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/v2/profiles/{profile_id}",
                headers=headers,
            )
            response.raise_for_status()
            return response.json()
    
    # ==========================================================
    # Sponsored Products - 商品推广
    # ==========================================================
    
    async def sp_list_campaigns(
        self,
        start_index: int = 0,
        count: int = 100,
        state_filter: Optional[str] = None,
        name: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """
        获取 Sponsored Products 广告活动列表
        
        Args:
            start_index: 起始索引
            count: 返回数量（最大100）
            state_filter: 状态过滤 (enabled, paused, archived)
            name: 名称过滤
        """
        headers = await self._get_headers()
        
        params = {
            "startIndex": start_index,
            "count": count,
        }
        
        if state_filter:
            params["stateFilter"] = state_filter
        if name:
            params["name"] = name
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/v2/sp/campaigns",
                headers=headers,
                params=params,
            )
            response.raise_for_status()
            return response.json()
    
    async def sp_get_campaign(self, campaign_id: str) -> Dict[str, Any]:
        """获取单个 SP 广告活动详情"""
        headers = await self._get_headers()
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/v2/sp/campaigns/{campaign_id}",
                headers=headers,
            )
            response.raise_for_status()
            return response.json()
    
    async def sp_create_campaign(self, campaign_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        创建 SP 广告活动
        
        campaign_data 示例:
        {
            "name": "My Campaign",
            "campaignType": "sponsoredProducts",
            "targetingType": "manual",
            "state": "enabled",
            "dailyBudget": 10.0,
            "startDate": "2024-03-01",
            "endDate": "2024-12-31"
        }
        """
        headers = await self._get_headers()
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/v2/sp/campaigns",
                headers=headers,
                json=campaign_data,
            )
            response.raise_for_status()
            return response.json()
    
    async def sp_update_campaign(self, campaign_id: str, campaign_data: Dict[str, Any]) -> Dict[str, Any]:
        """更新 SP 广告活动"""
        headers = await self._get_headers()
        
        async with httpx.AsyncClient() as client:
            response = await client.put(
                f"{self.base_url}/v2/sp/campaigns/{campaign_id}",
                headers=headers,
                json=campaign_data,
            )
            response.raise_for_status()
            return response.json()
    
    async def sp_list_ad_groups(
        self,
        campaign_id_filter: Optional[str] = None,
        start_index: int = 0,
        count: int = 100,
    ) -> List[Dict[str, Any]]:
        """
        获取 SP 广告组列表
        
        Args:
            campaign_id_filter: 按广告活动ID过滤
        """
        headers = await self._get_headers()
        
        params = {
            "startIndex": start_index,
            "count": count,
        }
        
        if campaign_id_filter:
            params["campaignIdFilter"] = campaign_id_filter
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/v2/sp/adGroups",
                headers=headers,
                params=params,
            )
            response.raise_for_status()
            return response.json()
    
    async def sp_create_ad_group(self, ad_group_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        创建 SP 广告组
        
        ad_group_data 示例:
        {
            "campaignId": "123456789",
            "name": "My Ad Group",
            "state": "enabled",
            "defaultBid": 1.0
        }
        """
        headers = await self._get_headers()
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/v2/sp/adGroups",
                headers=headers,
                json=ad_group_data,
            )
            response.raise_for_status()
            return response.json()
    
    async def sp_list_keywords(
        self,
        campaign_id_filter: Optional[str] = None,
        ad_group_id_filter: Optional[str] = None,
        start_index: int = 0,
        count: int = 100,
    ) -> List[Dict[str, Any]]:
        """获取 SP 关键词列表"""
        headers = await self._get_headers()
        
        params = {
            "startIndex": start_index,
            "count": count,
        }
        
        if campaign_id_filter:
            params["campaignIdFilter"] = campaign_id_filter
        if ad_group_id_filter:
            params["adGroupIdFilter"] = ad_group_id_filter
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/v2/sp/keywords",
                headers=headers,
                params=params,
            )
            response.raise_for_status()
            return response.json()
    
    async def sp_create_keyword(self, keyword_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        创建 SP 关键词
        
        keyword_data 示例:
        {
            "campaignId": "123456789",
            "adGroupId": "987654321",
            "keywordText": "coffee mug",
            "matchType": "phrase",
            "state": "enabled",
            "bid": 1.5
        }
        """
        headers = await self._get_headers()
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/v2/sp/keywords",
                headers=headers,
                json=keyword_data,
            )
            response.raise_for_status()
            return response.json()
    
    async def sp_list_product_ads(
        self,
        campaign_id_filter: Optional[str] = None,
        ad_group_id_filter: Optional[str] = None,
        start_index: int = 0,
        count: int = 100,
    ) -> List[Dict[str, Any]]:
        """获取 SP 商品广告列表"""
        headers = await self._get_headers()
        
        params = {
            "startIndex": start_index,
            "count": count,
        }
        
        if campaign_id_filter:
            params["campaignIdFilter"] = campaign_id_filter
        if ad_group_id_filter:
            params["adGroupIdFilter"] = ad_group_id_filter
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/v2/sp/productAds",
                headers=headers,
                params=params,
            )
            response.raise_for_status()
            return response.json()
    
    # ==========================================================
    # Sponsored Brands - 品牌推广
    # ==========================================================
    
    async def sb_list_campaigns(
        self,
        start_index: int = 0,
        count: int = 100,
    ) -> List[Dict[str, Any]]:
        """获取 Sponsored Brands 广告活动列表"""
        headers = await self._get_headers()
        
        params = {
            "startIndex": start_index,
            "count": count,
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/sb/v4/campaigns",
                headers=headers,
                params=params,
            )
            response.raise_for_status()
            return response.json()
    
    async def sb_create_campaign(self, campaign_data: Dict[str, Any]) -> Dict[str, Any]:
        """创建 SB 广告活动"""
        headers = await self._get_headers()
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/sb/v4/campaigns",
                headers=headers,
                json=campaign_data,
            )
            response.raise_for_status()
            return response.json()
    
    # ==========================================================
    # Reports API - 广告报告
    # ==========================================================
    
    async def create_report(
        self,
        report_type: str,
        report_date: Optional[str] = None,
        metrics: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """
        创建广告报告任务
        
        Args:
            report_type: 报告类型 (spCampaigns, sbCampaigns, etc.)
            report_date: 报告日期 (YYYY-MM-DD)
            metrics: 指标列表
        """
        headers = await self._get_headers()
        
        body = {
            "reportType": report_type,
        }
        
        if report_date:
            body["reportDate"] = report_date
        if metrics:
            body["metrics"] = ",".join(metrics)
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/v2/hsa/{report_type}/report",
                headers=headers,
                json=body,
            )
            response.raise_for_status()
            return response.json()
    
    async def get_report(self, report_id: str) -> Dict[str, Any]:
        """获取广告报告状态"""
        headers = await self._get_headers()
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/v2/reports/{report_id}",
                headers=headers,
            )
            response.raise_for_status()
            return response.json()
    
    async def download_report(self, report_id: str) -> str:
        """下载广告报告内容"""
        headers = await self._get_headers()
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/v2/reports/{report_id}/download",
                headers=headers,
            )
            response.raise_for_status()
            return response.text

    # ==========================================================
    # Sponsored Display - 展示广告 (新增)
    # ==========================================================
    
    async def sd_list_campaigns(
        self,
        start_index: int = 0,
        count: int = 100,
    ) -> List[Dict[str, Any]]:
        """
        获取 Sponsored Display 广告活动列表
        
        SD 广告特点:
        - 展示型广告，可在站内和站外展示
        - 支持受众定向和商品定向
        - 适合再营销和品牌曝光
        """
        headers = await self._get_headers()
        
        params = {
            "startIndex": start_index,
            "count": count,
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/sd/campaigns",
                headers=headers,
                params=params,
            )
            response.raise_for_status()
            return response.json()
    
    async def sd_get_campaign(self, campaign_id: str) -> Dict[str, Any]:
        """获取单个 SD 广告活动详情"""
        headers = await self._get_headers()
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/sd/campaigns/{campaign_id}",
                headers=headers,
            )
            response.raise_for_status()
            return response.json()
    
    async def sd_create_campaign(self, campaign_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        创建 SD 广告活动
        
        campaign_data 示例:
        {
            "name": "My SD Campaign",
            "tactic": "T00020",  # T00020=再营销, T00030=受众定向
            "state": "enabled",
            "budget": {
                "budgetType": "daily",
                "budget": 10.0
            },
            "startDate": "2024-03-01",
            "endDate": "2024-12-31"
        }
        """
        headers = await self._get_headers()
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/sd/campaigns",
                headers=headers,
                json=campaign_data,
            )
            response.raise_for_status()
            return response.json()
    
    async def sd_update_campaign(self, campaign_id: str, campaign_data: Dict[str, Any]) -> Dict[str, Any]:
        """更新 SD 广告活动"""
        headers = await self._get_headers()
        
        async with httpx.AsyncClient() as client:
            response = await client.put(
                f"{self.base_url}/sd/campaigns/{campaign_id}",
                headers=headers,
                json=campaign_data,
            )
            response.raise_for_status()
            return response.json()
    
    async def sd_delete_campaign(self, campaign_id: str) -> Dict[str, Any]:
        """删除 SD 广告活动"""
        headers = await self._get_headers()
        
        async with httpx.AsyncClient() as client:
            response = await client.delete(
                f"{self.base_url}/sd/campaigns/{campaign_id}",
                headers=headers,
            )
            response.raise_for_status()
            return response.json()
    
    async def sd_list_ad_groups(
        self,
        campaign_id_filter: Optional[str] = None,
        start_index: int = 0,
        count: int = 100,
    ) -> List[Dict[str, Any]]:
        """获取 SD 广告组列表"""
        headers = await self._get_headers()
        
        params = {
            "startIndex": start_index,
            "count": count,
        }
        
        if campaign_id_filter:
            params["campaignIdFilter"] = campaign_id_filter
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/sd/adGroups",
                headers=headers,
                params=params,
            )
            response.raise_for_status()
            return response.json()
    
    async def sd_create_ad_group(self, ad_group_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        创建 SD 广告组
        
        ad_group_data 示例:
        {
            "campaignId": "123456789",
            "name": "My SD Ad Group",
            "state": "enabled",
            "defaultBid": 1.0
        }
        """
        headers = await self._get_headers()
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/sd/adGroups",
                headers=headers,
                json=ad_group_data,
            )
            response.raise_for_status()
            return response.json()
    
    async def sd_list_targets(
        self,
        campaign_id_filter: Optional[str] = None,
        ad_group_id_filter: Optional[str] = None,
        start_index: int = 0,
        count: int = 100,
    ) -> List[Dict[str, Any]]:
        """
        获取 SD 定向目标列表
        
        SD 支持多种定向方式:
        - asinSameAs: 商品定向 (与指定ASIN类似)
        - asinCategorySameAs: 类目定向
        - viewsRemarketing: 再营销定向
        - purchasesRemarketing: 购买再营销
        """
        headers = await self._get_headers()
        
        params = {
            "startIndex": start_index,
            "count": count,
        }
        
        if campaign_id_filter:
            params["campaignIdFilter"] = campaign_id_filter
        if ad_group_id_filter:
            params["adGroupIdFilter"] = ad_group_id_filter
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/sd/targets",
                headers=headers,
                params=params,
            )
            response.raise_for_status()
            return response.json()
    
    async def sd_create_target(self, target_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        创建 SD 定向目标
        
        target_data 示例 (商品定向):
        {
            "campaignId": "123456789",
            "adGroupId": "987654321",
            "expression": {
                "type": "asinSameAs",
                "value": "B08N5WRWNW"
            },
            "bid": 1.5
        }
        
        target_data 示例 (再营销):
        {
            "campaignId": "123456789",
            "adGroupId": "987654321",
            "expression": {
                "type": "viewsRemarketing",
                "lookbackDays": 30
            },
            "bid": 2.0
        }
        """
        headers = await self._get_headers()
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/sd/targets",
                headers=headers,
                json=target_data,
            )
            response.raise_for_status()
            return response.json()
    
    async def sd_list_negative_targets(
        self,
        campaign_id_filter: Optional[str] = None,
        ad_group_id_filter: Optional[str] = None,
        start_index: int = 0,
        count: int = 100,
    ) -> List[Dict[str, Any]]:
        """获取 SD 否定定向列表"""
        headers = await self._get_headers()
        
        params = {
            "startIndex": start_index,
            "count": count,
        }
        
        if campaign_id_filter:
            params["campaignIdFilter"] = campaign_id_filter
        if ad_group_id_filter:
            params["adGroupIdFilter"] = ad_group_id_filter
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/sd/negativeTargets",
                headers=headers,
                params=params,
            )
            response.raise_for_status()
            return response.json()
    
    async def sd_list_creatives(
        self,
        campaign_id_filter: Optional[str] = None,
        ad_group_id_filter: Optional[str] = None,
        start_index: int = 0,
        count: int = 100,
    ) -> List[Dict[str, Any]]:
        """
        获取 SD 创意列表
        
        SD 创意可以是:
        - 商品图片 (自动从ASIN获取)
        - 自定义图片
        - 视频
        """
        headers = await self._get_headers()
        
        params = {
            "startIndex": start_index,
            "count": count,
        }
        
        if campaign_id_filter:
            params["campaignIdFilter"] = campaign_id_filter
        if ad_group_id_filter:
            params["adGroupIdFilter"] = ad_group_id_filter
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/sd/creatives",
                headers=headers,
                params=params,
            )
            response.raise_for_status()
            return response.json()
    
    async def sd_create_creative(self, creative_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        创建 SD 创意
        
        creative_data 示例:
        {
            "campaignId": "123456789",
            "adGroupId": "987654321",
            "type": "productCollection",
            "asins": ["B08N5WRWNW", "B08N5M7S6K"]
        }
        """
        headers = await self._get_headers()
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/sd/creatives",
                headers=headers,
                json=creative_data,
            )
            response.raise_for_status()
            return response.json()


# 全局 Advertising API 客户端实例
amazon_ads_client = AmazonAdsAPI(region="sandbox")  # 默认使用沙盒环境
