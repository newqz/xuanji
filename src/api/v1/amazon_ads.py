"""
Amazon Advertising API 路由
广告管理接口
"""
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, HTTPException, Query, status

from adapters.amazon.ads_api import amazon_ads_client, AmazonAdsAPI

router = APIRouter()


# ==========================================================
# Profiles - 广告账户管理
# ==========================================================

@router.get("/profiles")
async def list_profiles():
    """
    获取可用的广告账户列表
    
    返回当前卖家可访问的所有广告账户（Profile）
    """
    try:
        profiles = await amazon_ads_client.list_profiles()
        return {
            "success": True,
            "message": f"获取到 {len(profiles)} 个广告账户",
            "data": profiles,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取广告账户失败: {str(e)}"
        )


@router.get("/profiles/{profile_id}")
async def get_profile(profile_id: str):
    """获取指定广告账户详情"""
    try:
        profile = await amazon_ads_client.get_profile(profile_id)
        return {
            "success": True,
            "data": profile,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取广告账户详情失败: {str(e)}"
        )


# ==========================================================
# Sponsored Products - 商品推广
# ==========================================================

@router.get("/sp/campaigns")
async def sp_list_campaigns(
    start_index: int = Query(0, description="起始索引"),
    count: int = Query(100, ge=1, le=100, description="返回数量"),
    state_filter: Optional[str] = Query(None, description="状态过滤 (enabled/paused/archived)"),
    name: Optional[str] = Query(None, description="名称过滤"),
):
    """获取 Sponsored Products 广告活动列表"""
    try:
        campaigns = await amazon_ads_client.sp_list_campaigns(
            start_index=start_index,
            count=count,
            state_filter=state_filter,
            name=name,
        )
        return {
            "success": True,
            "message": f"获取到 {len(campaigns)} 个广告活动",
            "data": campaigns,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取广告活动失败: {str(e)}"
        )


@router.get("/sp/campaigns/{campaign_id}")
async def sp_get_campaign(campaign_id: str):
    """获取单个 SP 广告活动详情"""
    try:
        campaign = await amazon_ads_client.sp_get_campaign(campaign_id)
        return {
            "success": True,
            "data": campaign,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取广告活动详情失败: {str(e)}"
        )


@router.post("/sp/campaigns")
async def sp_create_campaign(campaign_data: Dict[str, Any]):
    """
    创建 SP 广告活动
    
    请求体示例:
    ```json
    {
        "name": "My Campaign",
        "campaignType": "sponsoredProducts",
        "targetingType": "manual",
        "state": "enabled",
        "dailyBudget": 10.0,
        "startDate": "2024-03-01",
        "endDate": "2024-12-31"
    }
    ```
    """
    try:
        result = await amazon_ads_client.sp_create_campaign(campaign_data)
        return {
            "success": True,
            "message": "广告活动已创建",
            "data": result,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"创建广告活动失败: {str(e)}"
        )


@router.put("/sp/campaigns/{campaign_id}")
async def sp_update_campaign(campaign_id: str, campaign_data: Dict[str, Any]):
    """更新 SP 广告活动"""
    try:
        result = await amazon_ads_client.sp_update_campaign(campaign_id, campaign_data)
        return {
            "success": True,
            "message": "广告活动已更新",
            "data": result,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"更新广告活动失败: {str(e)}"
        )


@router.get("/sp/adGroups")
async def sp_list_ad_groups(
    campaign_id_filter: Optional[str] = Query(None, description="按广告活动ID过滤"),
    start_index: int = Query(0, description="起始索引"),
    count: int = Query(100, ge=1, le=100, description="返回数量"),
):
    """获取 SP 广告组列表"""
    try:
        ad_groups = await amazon_ads_client.sp_list_ad_groups(
            campaign_id_filter=campaign_id_filter,
            start_index=start_index,
            count=count,
        )
        return {
            "success": True,
            "message": f"获取到 {len(ad_groups)} 个广告组",
            "data": ad_groups,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取广告组失败: {str(e)}"
        )


@router.post("/sp/adGroups")
async def sp_create_ad_group(ad_group_data: Dict[str, Any]):
    """
    创建 SP 广告组
    
    请求体示例:
    ```json
    {
        "campaignId": "123456789",
        "name": "My Ad Group",
        "state": "enabled",
        "defaultBid": 1.0
    }
    ```
    """
    try:
        result = await amazon_ads_client.sp_create_ad_group(ad_group_data)
        return {
            "success": True,
            "message": "广告组已创建",
            "data": result,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"创建广告组失败: {str(e)}"
        )


@router.get("/sp/keywords")
async def sp_list_keywords(
    campaign_id_filter: Optional[str] = Query(None, description="按广告活动ID过滤"),
    ad_group_id_filter: Optional[str] = Query(None, description="按广告组ID过滤"),
    start_index: int = Query(0, description="起始索引"),
    count: int = Query(100, ge=1, le=100, description="返回数量"),
):
    """获取 SP 关键词列表"""
    try:
        keywords = await amazon_ads_client.sp_list_keywords(
            campaign_id_filter=campaign_id_filter,
            ad_group_id_filter=ad_group_id_filter,
            start_index=start_index,
            count=count,
        )
        return {
            "success": True,
            "message": f"获取到 {len(keywords)} 个关键词",
            "data": keywords,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取关键词失败: {str(e)}"
        )


@router.post("/sp/keywords")
async def sp_create_keyword(keyword_data: Dict[str, Any]):
    """
    创建 SP 关键词
    
    请求体示例:
    ```json
    {
        "campaignId": "123456789",
        "adGroupId": "987654321",
        "keywordText": "coffee mug",
        "matchType": "phrase",
        "state": "enabled",
        "bid": 1.5
    }
    ```
    """
    try:
        result = await amazon_ads_client.sp_create_keyword(keyword_data)
        return {
            "success": True,
            "message": "关键词已创建",
            "data": result,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"创建关键词失败: {str(e)}"
        )


@router.get("/sp/productAds")
async def sp_list_product_ads(
    campaign_id_filter: Optional[str] = Query(None, description="按广告活动ID过滤"),
    ad_group_id_filter: Optional[str] = Query(None, description="按广告组ID过滤"),
    start_index: int = Query(0, description="起始索引"),
    count: int = Query(100, ge=1, le=100, description="返回数量"),
):
    """获取 SP 商品广告列表"""
    try:
        product_ads = await amazon_ads_client.sp_list_product_ads(
            campaign_id_filter=campaign_id_filter,
            ad_group_id_filter=ad_group_id_filter,
            start_index=start_index,
            count=count,
        )
        return {
            "success": True,
            "message": f"获取到 {len(product_ads)} 个商品广告",
            "data": product_ads,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取商品广告失败: {str(e)}"
        )


# ==========================================================
# Sponsored Brands - 品牌推广
# ==========================================================

@router.get("/sb/campaigns")
async def sb_list_campaigns(
    start_index: int = Query(0, description="起始索引"),
    count: int = Query(100, ge=1, le=100, description="返回数量"),
):
    """获取 Sponsored Brands 广告活动列表"""
    try:
        campaigns = await amazon_ads_client.sb_list_campaigns(
            start_index=start_index,
            count=count,
        )
        return {
            "success": True,
            "message": f"获取到 {len(campaigns)} 个品牌推广活动",
            "data": campaigns,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取品牌推广活动失败: {str(e)}"
        )


@router.post("/sb/campaigns")
async def sb_create_campaign(campaign_data: Dict[str, Any]):
    """创建 SB 广告活动"""
    try:
        result = await amazon_ads_client.sb_create_campaign(campaign_data)
        return {
            "success": True,
            "message": "品牌推广活动已创建",
            "data": result,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"创建品牌推广活动失败: {str(e)}"
        )


# ==========================================================
# Reports - 广告报告
# ==========================================================

@router.post("/reports")
async def create_report(
    report_type: str = Query(..., description="报告类型 (spCampaigns, sbCampaigns, etc.)"),
    report_date: Optional[str] = Query(None, description="报告日期 (YYYY-MM-DD)"),
    metrics: Optional[str] = Query(None, description="指标列表，逗号分隔"),
):
    """
    创建广告报告任务
    
    常用报告类型:
    - `spCampaigns`: Sponsored Products 广告活动报告
    - `sbCampaigns`: Sponsored Brands 广告活动报告
    """
    try:
        metrics_list = metrics.split(",") if metrics else None
        result = await amazon_ads_client.create_report(
            report_type=report_type,
            report_date=report_date,
            metrics=metrics_list,
        )
        return {
            "success": True,
            "message": "广告报告任务已创建",
            "data": result,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"创建广告报告失败: {str(e)}"
        )


@router.get("/reports/{report_id}")
async def get_report_status(report_id: str):
    """获取广告报告状态"""
    try:
        report = await amazon_ads_client.get_report(report_id)
        return {
            "success": True,
            "report_id": report_id,
            "status": report.get("status"),
            "data": report,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取广告报告状态失败: {str(e)}"
        )


@router.get("/reports/{report_id}/download")
async def download_report(report_id: str):
    """下载广告报告内容"""
    try:
        content = await amazon_ads_client.download_report(report_id)
        return {
            "success": True,
            "report_id": report_id,
            "content": content[:5000] if len(content) > 5000 else content,
            "content_truncated": len(content) > 5000,
            "total_length": len(content),
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"下载广告报告失败: {str(e)}"
        )


# ==========================================================
# Sponsored Display - 展示广告 (新增)
# ==========================================================

@router.get("/sd/campaigns")
async def sd_list_campaigns(
    start_index: int = Query(0, description="起始索引"),
    count: int = Query(100, ge=1, le=100, description="返回数量"),
):
    """
    获取 Sponsored Display 广告活动列表
    
    SD 广告特点:
    - 展示型广告，可在站内和站外展示
    - 支持受众定向和商品定向
    - 适合再营销和品牌曝光
    """
    try:
        campaigns = await amazon_ads_client.sd_list_campaigns(
            start_index=start_index,
            count=count,
        )
        return {
            "success": True,
            "message": f"获取到 {len(campaigns)} 个SD广告活动",
            "data": campaigns,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取SD广告活动失败: {str(e)}"
        )


@router.get("/sd/campaigns/{campaign_id}")
async def sd_get_campaign(campaign_id: str):
    """获取单个 SD 广告活动详情"""
    try:
        campaign = await amazon_ads_client.sd_get_campaign(campaign_id)
        return {
            "success": True,
            "data": campaign,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取SD广告活动详情失败: {str(e)}"
        )


@router.post("/sd/campaigns")
async def sd_create_campaign(campaign_data: Dict[str, Any]):
    """
    创建 SD 广告活动
    
    请求体示例:
    ```json
    {
        "name": "My SD Campaign",
        "tactic": "T00020",
        "state": "enabled",
        "budget": {
            "budgetType": "daily",
            "budget": 10.0
        },
        "startDate": "2024-03-01",
        "endDate": "2024-12-31"
    }
    ```
    
    Tactic 说明:
    - T00020: 再营销 (Views Remarketing)
    - T00030: 受众定向 (Audiences)
    """
    try:
        result = await amazon_ads_client.sd_create_campaign(campaign_data)
        return {
            "success": True,
            "message": "SD广告活动已创建",
            "data": result,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"创建SD广告活动失败: {str(e)}"
        )


@router.put("/sd/campaigns/{campaign_id}")
async def sd_update_campaign(campaign_id: str, campaign_data: Dict[str, Any]):
    """更新 SD 广告活动"""
    try:
        result = await amazon_ads_client.sd_update_campaign(campaign_id, campaign_data)
        return {
            "success": True,
            "message": "SD广告活动已更新",
            "data": result,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"更新SD广告活动失败: {str(e)}"
        )


@router.delete("/sd/campaigns/{campaign_id}")
async def sd_delete_campaign(campaign_id: str):
    """删除 SD 广告活动"""
    try:
        result = await amazon_ads_client.sd_delete_campaign(campaign_id)
        return {
            "success": True,
            "message": "SD广告活动已删除",
            "data": result,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"删除SD广告活动失败: {str(e)}"
        )


@router.get("/sd/adGroups")
async def sd_list_ad_groups(
    campaign_id_filter: Optional[str] = Query(None, description="按广告活动ID过滤"),
    start_index: int = Query(0, description="起始索引"),
    count: int = Query(100, ge=1, le=100, description="返回数量"),
):
    """获取 SD 广告组列表"""
    try:
        ad_groups = await amazon_ads_client.sd_list_ad_groups(
            campaign_id_filter=campaign_id_filter,
            start_index=start_index,
            count=count,
        )
        return {
            "success": True,
            "message": f"获取到 {len(ad_groups)} 个SD广告组",
            "data": ad_groups,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取SD广告组失败: {str(e)}"
        )


@router.post("/sd/adGroups")
async def sd_create_ad_group(ad_group_data: Dict[str, Any]):
    """
    创建 SD 广告组
    
    请求体示例:
    ```json
    {
        "campaignId": "123456789",
        "name": "My SD Ad Group",
        "state": "enabled",
        "defaultBid": 1.0
    }
    ```
    """
    try:
        result = await amazon_ads_client.sd_create_ad_group(ad_group_data)
        return {
            "success": True,
            "message": "SD广告组已创建",
            "data": result,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"创建SD广告组失败: {str(e)}"
        )


@router.get("/sd/targets")
async def sd_list_targets(
    campaign_id_filter: Optional[str] = Query(None, description="按广告活动ID过滤"),
    ad_group_id_filter: Optional[str] = Query(None, description="按广告组ID过滤"),
    start_index: int = Query(0, description="起始索引"),
    count: int = Query(100, ge=1, le=100, description="返回数量"),
):
    """
    获取 SD 定向目标列表
    
    SD 支持多种定向方式:
    - asinSameAs: 商品定向
    - asinCategorySameAs: 类目定向
    - viewsRemarketing: 再营销定向
    - purchasesRemarketing: 购买再营销
    """
    try:
        targets = await amazon_ads_client.sd_list_targets(
            campaign_id_filter=campaign_id_filter,
            ad_group_id_filter=ad_group_id_filter,
            start_index=start_index,
            count=count,
        )
        return {
            "success": True,
            "message": f"获取到 {len(targets)} 个SD定向目标",
            "data": targets,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取SD定向目标失败: {str(e)}"
        )


@router.post("/sd/targets")
async def sd_create_target(target_data: Dict[str, Any]):
    """
    创建 SD 定向目标
    
    商品定向示例:
    ```json
    {
        "campaignId": "123456789",
        "adGroupId": "987654321",
        "expression": {
            "type": "asinSameAs",
            "value": "B08N5WRWNW"
        },
        "bid": 1.5
    }
    ```
    
    再营销示例:
    ```json
    {
        "campaignId": "123456789",
        "adGroupId": "987654321",
        "expression": {
            "type": "viewsRemarketing",
            "lookbackDays": 30
        },
        "bid": 2.0
    }
    ```
    """
    try:
        result = await amazon_ads_client.sd_create_target(target_data)
        return {
            "success": True,
            "message": "SD定向目标已创建",
            "data": result,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"创建SD定向目标失败: {str(e)}"
        )


@router.get("/sd/negativeTargets")
async def sd_list_negative_targets(
    campaign_id_filter: Optional[str] = Query(None, description="按广告活动ID过滤"),
    ad_group_id_filter: Optional[str] = Query(None, description="按广告组ID过滤"),
    start_index: int = Query(0, description="起始索引"),
    count: int = Query(100, ge=1, le=100, description="返回数量"),
):
    """获取 SD 否定定向列表"""
    try:
        targets = await amazon_ads_client.sd_list_negative_targets(
            campaign_id_filter=campaign_id_filter,
            ad_group_id_filter=ad_group_id_filter,
            start_index=start_index,
            count=count,
        )
        return {
            "success": True,
            "message": f"获取到 {len(targets)} 个SD否定定向",
            "data": targets,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取SD否定定向失败: {str(e)}"
        )


@router.get("/sd/creatives")
async def sd_list_creatives(
    campaign_id_filter: Optional[str] = Query(None, description="按广告活动ID过滤"),
    ad_group_id_filter: Optional[str] = Query(None, description="按广告组ID过滤"),
    start_index: int = Query(0, description="起始索引"),
    count: int = Query(100, ge=1, le=100, description="返回数量"),
):
    """获取 SD 创意列表"""
    try:
        creatives = await amazon_ads_client.sd_list_creatives(
            campaign_id_filter=campaign_id_filter,
            ad_group_id_filter=ad_group_id_filter,
            start_index=start_index,
            count=count,
        )
        return {
            "success": True,
            "message": f"获取到 {len(creatives)} 个SD创意",
            "data": creatives,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取SD创意失败: {str(e)}"
        )


@router.post("/sd/creatives")
async def sd_create_creative(creative_data: Dict[str, Any]):
    """
    创建 SD 创意
    
    请求体示例:
    ```json
    {
        "campaignId": "123456789",
        "adGroupId": "987654321",
        "type": "productCollection",
        "asins": ["B08N5WRWNW", "B08N5M7S6K"]
    }
    ```
    """
    try:
        result = await amazon_ads_client.sd_create_creative(creative_data)
        return {
            "success": True,
            "message": "SD创意已创建",
            "data": result,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"创建SD创意失败: {str(e)}"
        )
