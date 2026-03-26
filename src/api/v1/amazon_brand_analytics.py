"""
Amazon Brand Analytics 路由
品牌分析数据接口

灵犀集成: 提供关键词洞察、市场篮子分析、复购数据、人群统计
"""
from datetime import datetime, timedelta
from typing import Optional

from fastapi import APIRouter, HTTPException, Query, status

from services.brand_analytics_service import brand_analytics_service, BrandAnalyticsReportType

router = APIRouter()


# ==========================================================
# 搜索词报告 (Search Terms Report)
# ==========================================================

@router.post("/search-terms/report")
async def create_search_terms_report(
    report_date: Optional[str] = Query(None, description="报告日期 (YYYY-MM-DD)，默认昨天"),
    marketplace_id: str = Query("ATVPDKIKX0DER", description="市场ID"),
):
    """
    创建搜索词报告
    
    包含数据:
    - 搜索词 (Search Term)
    - 搜索频率排名 (Search Frequency Rank)
    - 点击量最高的 ASIN
    - 购买量最高的 ASIN
    
    灵犀应用: 关键词研究、竞品分析、广告优化
    """
    try:
        result = await brand_analytics_service.create_search_terms_report(
            report_date=report_date,
            marketplace_id=marketplace_id,
        )
        
        return {
            "success": True,
            "message": "搜索词报告任务已创建",
            "report_id": result.get("reportId"),
            "data": result,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"创建搜索词报告失败: {str(e)}"
        )


@router.get("/search-terms/top")
async def get_top_search_terms(
    report_document_id: str = Query(..., description="报告文档ID"),
    limit: int = Query(100, ge=1, le=1000, description="返回数量"),
):
    """
    获取热门搜索词 (灵犀专用)
    
    返回搜索频率最高的关键词列表
    """
    try:
        terms = await brand_analytics_service.get_top_search_terms(
            report_document_id=report_document_id,
            limit=limit,
        )
        
        return {
            "success": True,
            "message": f"获取到 {len(terms)} 个搜索词",
            "data": terms,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取热门搜索词失败: {str(e)}"
        )


@router.get("/search-terms/by-asin/{asin}")
async def get_search_terms_by_asin(
    asin: str,
    report_document_id: str = Query(..., description="报告文档ID"),
):
    """
    获取指定 ASIN 的相关搜索词 (灵犀专用)
    
    返回与该 ASIN 相关的所有搜索词
    """
    try:
        terms = await brand_analytics_service.get_search_terms_by_asin(
            report_document_id=report_document_id,
            asin=asin,
        )
        
        return {
            "success": True,
            "message": f"获取到 {len(terms)} 个相关搜索词",
            "data": terms,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取ASIN相关搜索词失败: {str(e)}"
        )


# ==========================================================
# 市场篮子分析 (Market Basket Analysis)
# ==========================================================

@router.post("/market-basket/report")
async def create_market_basket_report(
    report_date: Optional[str] = Query(None, description="报告日期 (YYYY-MM-DD)，默认昨天"),
    marketplace_id: str = Query("ATVPDKIKX0DER", description="市场ID"),
):
    """
    创建市场篮子分析报告
    
    包含数据:
    - 参考 ASIN (Reference ASIN)
    - 一起购买的 ASIN (Purchased ASIN)
    - 组合购买百分比 (Combination %)
    
    灵犀应用: 捆绑销售建议、交叉销售策略
    """
    try:
        result = await brand_analytics_service.create_market_basket_report(
            report_date=report_date,
            marketplace_id=marketplace_id,
        )
        
        return {
            "success": True,
            "message": "市场篮子分析报告任务已创建",
            "report_id": result.get("reportId"),
            "data": result,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"创建市场篮子分析报告失败: {str(e)}"
        )


@router.get("/market-basket/frequently-bought-together/{asin}")
async def get_frequently_bought_together(
    asin: str,
    report_document_id: str = Query(..., description="报告文档ID"),
    limit: int = Query(10, ge=1, le=50, description="返回数量"),
):
    """
    获取经常一起购买的商品 (灵犀专用)
    
    返回与指定 ASIN 经常一起购买的商品列表
    """
    try:
        items = await brand_analytics_service.get_frequently_bought_together(
            report_document_id=report_document_id,
            asin=asin,
            limit=limit,
        )
        
        return {
            "success": True,
            "message": f"获取到 {len(items)} 个经常一起购买的商品",
            "data": items,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取经常一起购买的商品失败: {str(e)}"
        )


# ==========================================================
# 重复购买行为 (Repeat Purchase Behavior)
# ==========================================================

@router.post("/repeat-purchase/report")
async def create_repeat_purchase_report(
    report_period: str = Query("WEEK", description="报告周期 (WEEK/MONTH)"),
    marketplace_id: str = Query("ATVPDKIKX0DER", description="市场ID"),
):
    """
    创建重复购买行为报告
    
    包含数据:
    - ASIN
    - 重复购买订单百分比 (% of Orders)
    - 重复购买销售百分比 (% of Sales)
    - 唯一客户数 (Unique Customers)
    
    灵犀应用: 客户忠诚度分析、复购策略
    """
    try:
        result = await brand_analytics_service.create_repeat_purchase_report(
            report_period=report_period,
            marketplace_id=marketplace_id,
        )
        
        return {
            "success": True,
            "message": "重复购买行为报告任务已创建",
            "report_id": result.get("reportId"),
            "data": result,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"创建重复购买行为报告失败: {str(e)}"
        )


@router.get("/repeat-purchase/metrics")
async def get_repeat_purchase_metrics(
    report_document_id: str = Query(..., description="报告文档ID"),
    asin: Optional[str] = Query(None, description="ASIN (可选，不传返回整体统计)"),
):
    """
    获取重复购买指标 (灵犀专用)
    
    返回整体或指定 ASIN 的复购指标
    """
    try:
        metrics = await brand_analytics_service.get_repeat_purchase_metrics(
            report_document_id=report_document_id,
            asin=asin,
        )
        
        return {
            "success": True,
            "data": metrics,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取重复购买指标失败: {str(e)}"
        )


# ==========================================================
# 人群统计 (Demographics)
# ==========================================================

@router.post("/demographics/report")
async def create_demographics_report(
    report_period: str = Query("WEEK", description="报告周期 (WEEK/MONTH)"),
    marketplace_id: str = Query("ATVPDKIKX0DER", description="市场ID"),
):
    """
    创建人群统计报告
    
    包含数据:
    - 年龄段分布 (Age Range)
    - 家庭收入分布 (Household Income)
    - 教育程度 (Education)
    - 性别 (Gender)
    - 婚姻状况 (Marital Status)
    
    灵犀应用: 精准定位受众、广告定向
    """
    try:
        result = await brand_analytics_service.create_demographics_report(
            report_period=report_period,
            marketplace_id=marketplace_id,
        )
        
        return {
            "success": True,
            "message": "人群统计报告任务已创建",
            "report_id": result.get("reportId"),
            "data": result,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"创建人群统计报告失败: {str(e)}"
        )


@router.get("/demographics/summary/{asin}")
async def get_demographics_summary(
    asin: str,
    report_document_id: str = Query(..., description="报告文档ID"),
):
    """
    获取人群统计摘要 (灵犀专用)
    
    返回指定 ASIN 的主要受众特征
    """
    try:
        summary = await brand_analytics_service.get_demographics_summary(
            report_document_id=report_document_id,
            asin=asin,
        )
        
        return {
            "success": True,
            "data": summary,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取人群统计摘要失败: {str(e)}"
        )


# ==========================================================
# 商品比较和替代购买 (Item Comparison & Alternate Purchase)
# ==========================================================

@router.post("/item-comparison/report")
async def create_item_comparison_report(
    report_date: Optional[str] = Query(None, description="报告日期 (YYYY-MM-DD)，默认昨天"),
    marketplace_id: str = Query("ATVPDKIKX0DER", description="市场ID"),
):
    """
    创建商品比较和替代购买报告
    
    包含数据:
    - 参考 ASIN (Reference ASIN)
    - 被比较的 ASIN (Compared ASIN)
    - 比较次数 (Comparison Count)
    - 替代购买的 ASIN (Alternate Purchase ASIN)
    - 替代购买次数 (Alternate Purchase Count)
    
    灵犀应用: 竞品分析、差异化策略
    """
    try:
        result = await brand_analytics_service.create_item_comparison_report(
            report_date=report_date,
            marketplace_id=marketplace_id,
        )
        
        return {
            "success": True,
            "message": "商品比较报告任务已创建",
            "report_id": result.get("reportId"),
            "data": result,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"创建商品比较报告失败: {str(e)}"
        )


@router.get("/item-comparison/insights/{asin}")
async def get_competitor_insights(
    asin: str,
    report_document_id: str = Query(..., description="报告文档ID"),
):
    """
    获取竞品洞察 (灵犀专用)
    
    返回与指定 ASIN 经常被比较的竞品和替代购买商品
    """
    try:
        insights = await brand_analytics_service.get_competitor_insights(
            report_document_id=report_document_id,
            asin=asin,
        )
        
        return {
            "success": True,
            "data": insights,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取竞品洞察失败: {str(e)}"
        )


# ==========================================================
# 报告通用接口
# ==========================================================

@router.get("/reports/{report_document_id}/download")
async def download_brand_analytics_report(
    report_document_id: str,
):
    """下载并解析 Brand Analytics 报告"""
    try:
        data = await brand_analytics_service.download_and_parse_report(
            report_document_id=report_document_id,
        )
        
        return {
            "success": True,
            "message": f"解析到 {len(data)} 条记录",
            "data": data[:100],  # 限制返回前100条
            "total": len(data),
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"下载报告失败: {str(e)}"
        )
