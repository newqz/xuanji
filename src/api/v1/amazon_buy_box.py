"""
Amazon Buy Box Analytics 路由
购物车占有率分析与价格监控接口

灵犀集成: 自动调价策略、竞争分析、价格建议
"""
from typing import List, Optional

from fastapi import APIRouter, HTTPException, Query, status

from services.buy_box_analytics_service import buy_box_analytics_service

router = APIRouter()


@router.get("/status/{asin}")
async def get_buy_box_status(
    asin: str,
    marketplace_id: str = Query("ATVPDKIKX0DER", description="市场ID"),
):
    """
    获取 Buy Box 状态
    
    返回当前 ASIN 的 Buy Box 归属情况和价格信息
    
    - **asin**: ASIN
    - **marketplace_id**: 市场ID
    """
    try:
        result = await buy_box_analytics_service.get_buy_box_status(
            asin=asin,
            marketplace_id=marketplace_id,
        )
        
        return {
            "success": True,
            "data": result,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取 Buy Box 状态失败: {str(e)}"
        )


@router.get("/competition/{asin}")
async def analyze_buy_box_competition(
    asin: str,
):
    """
    分析 Buy Box 竞争情况 (灵犀专用)
    
    提供竞争格局分析，包括:
    - 卖家数量和类型
    - 价格分布
    - 竞争建议
    
    返回结构:
    ```json
    {
        "asin": "B08N5WRWNW",
        "total_sellers": 8,
        "fba_sellers": 5,
        "fbm_sellers": 3,
        "price_range": { "min": 27.99, "max": 34.99, "avg": 30.50 },
        "our_position": 3,
        "competitors": [...],
        "recommendations": ["..."]
    }
    ```
    """
    try:
        result = await buy_box_analytics_service.analyze_buy_box_competition(asin)
        
        return {
            "success": True,
            "data": result,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"分析 Buy Box 竞争失败: {str(e)}"
        )


@router.get("/recommendation/{asin}")
async def get_price_recommendation(
    asin: str,
    target_win_rate: float = Query(0.80, ge=0.0, le=1.0, description="目标 Buy Box 占有率"),
):
    """
    获取价格建议 (灵犀专用)
    
    AI 定价建议，帮助优化 Buy Box 占有率
    
    返回结构:
    ```json
    {
        "asin": "B08N5WRWNW",
        "current_price": 29.99,
        "recommended_price": 28.99,
        "expected_win_rate": 0.85,
        "price_adjustment": -1.00,
        "reasoning": ["..."],
        "risk_level": "low"
    }
    ```
    """
    try:
        result = await buy_box_analytics_service.get_price_recommendation(
            asin=asin,
            target_win_rate=target_win_rate,
        )
        
        return {
            "success": True,
            "data": result,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取价格建议失败: {str(e)}"
        )


@router.post("/batch-analyze")
async def batch_analyze_asins(
    asins: List[str] = Query(..., description="ASIN列表，最多20个"),
):
    """
    批量分析多个 ASIN (灵犀专用)
    
    快速筛选需要关注的产品
    
    请求示例:
    ```json
    ["B08N5WRWNW", "B08N5M7S6K", "B08KG9M3K4"]
    ```
    
    返回结构:
    ```json
    [
        {
            "asin": "B08N5WRWNW",
            "status": "winning",  // winning, losing, competitive
            "priority": "high",
            "action_required": true
        }
    ]
    ```
    """
    try:
        if len(asins) > 20:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="最多支持 20 个 ASIN"
            )
        
        result = await buy_box_analytics_service.batch_analyze_asins(asins)
        
        # 统计
        winning = sum(1 for r in result if r.get("status") == "winning")
        losing = sum(1 for r in result if r.get("status") == "losing")
        action_required = sum(1 for r in result if r.get("action_required"))
        
        return {
            "success": True,
            "summary": {
                "total": len(result),
                "winning": winning,
                "losing": losing,
                "action_required": action_required,
            },
            "data": result,
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"批量分析失败: {str(e)}"
        )


@router.get("/dashboard")
async def get_buy_box_dashboard(
    asins: str = Query(..., description="ASIN列表，逗号分隔"),
):
    """
    获取 Buy Box 监控仪表板 (灵犀专用)
    
    综合展示多个 ASIN 的 Buy Box 状态
    
    返回结构:
    ```json
    {
        "summary": {
            "total_products": 10,
            "winning_buy_box": 6,
            "losing_buy_box": 3,
            "at_risk": 1
        },
        "products": [...]
    }
    ```
    """
    try:
        asin_list = [a.strip() for a in asins.split(",")][:20]
        
        results = await buy_box_analytics_service.batch_analyze_asins(asin_list)
        
        # 汇总统计
        winning = sum(1 for r in results if r.get("status") == "winning")
        losing = sum(1 for r in results if r.get("status") == "losing")
        competitive = sum(1 for r in results if r.get("status") == "competitive")
        
        return {
            "success": True,
            "summary": {
                "total_products": len(results),
                "winning_buy_box": winning,
                "losing_buy_box": losing,
                "competitive": competitive,
                "win_rate": round(winning / len(results) * 100, 2) if results else 0,
            },
            "products": results,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取仪表板失败: {str(e)}"
        )
