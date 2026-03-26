"""
Amazon Finances API 路由
财务数据查询接口

灵犀集成: 提供利润分析、财务摘要等结构化数据
"""
from datetime import datetime, timedelta
from typing import Optional

from fastapi import APIRouter, HTTPException, Query, status

from adapters.amazon.finances_api import amazon_finances_client

router = APIRouter()


# ==========================================================
# 财务事件组 (Financial Event Groups)
# ==========================================================

@router.get("/event-groups")
async def list_financial_event_groups(
    days: int = Query(30, ge=1, le=365, description="查询最近几天的数据"),
    max_results: int = Query(100, ge=1, le=100, description="最大返回数量"),
    next_token: Optional[str] = Query(None, description="分页令牌"),
):
    """
    获取财务事件组列表
    
    财务事件组是按结算周期分组的财务数据集合。
    每个组包含一段时间内的所有交易和费用。
    
    - **days**: 查询最近几天的数据
    - **max_results**: 最大返回数量
    """
    try:
        end_time = datetime.utcnow()
        start_time = end_time - timedelta(days=days)
        
        result = await amazon_finances_client.list_financial_event_groups(
            posted_after=start_time,
            posted_before=end_time,
            max_results=max_results,
            next_token=next_token,
        )
        
        groups = result.get("payload", {}).get("financialEventGroupList", [])
        
        return {
            "success": True,
            "message": f"获取到 {len(groups)} 个财务事件组",
            "data": result,
            "total": len(groups),
            "next_token": result.get("payload", {}).get("nextToken"),
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取财务事件组失败: {str(e)}"
        )


@router.get("/event-groups/{event_group_id}/events")
async def get_financial_event_group(
    event_group_id: str,
    max_results: int = Query(100, ge=1, le=100, description="最大返回数量"),
    next_token: Optional[str] = Query(None, description="分页令牌"),
):
    """获取指定财务事件组的详细事件"""
    try:
        result = await amazon_finances_client.get_financial_event_group(
            event_group_id=event_group_id,
            max_results=max_results,
            next_token=next_token,
        )
        
        return {
            "success": True,
            "data": result,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取财务事件组详情失败: {str(e)}"
        )


# ==========================================================
# 财务事件 (Financial Events)
# ==========================================================

@router.get("/events")
async def list_financial_events(
    days: int = Query(7, ge=1, le=365, description="查询最近几天的数据"),
    max_results: int = Query(100, ge=1, le=100, description="最大返回数量"),
    next_token: Optional[str] = Query(None, description="分页令牌"),
):
    """
    获取财务事件列表
    
    可获取所有类型的财务事件:
    - 订单付款、运费、FBA费用、佣金、退款、调整、服务费、转账、贷款
    """
    try:
        end_time = datetime.utcnow()
        start_time = end_time - timedelta(days=days)
        
        result = await amazon_finances_client.list_financial_events(
            posted_after=start_time,
            posted_before=end_time,
            max_results=max_results,
            next_token=next_token,
        )
        
        return {
            "success": True,
            "data": result,
            "next_token": result.get("payload", {}).get("nextToken"),
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取财务事件失败: {str(e)}"
        )


@router.get("/orders/{order_id}/events")
async def list_financial_events_by_order(
    order_id: str,
    max_results: int = Query(100, ge=1, le=100, description="最大返回数量"),
):
    """获取指定订单的财务事件"""
    try:
        result = await amazon_finances_client.list_financial_events_by_order(
            order_id=order_id,
            max_results=max_results,
        )
        
        return {
            "success": True,
            "order_id": order_id,
            "data": result,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取订单财务事件失败: {str(e)}"
        )


# ==========================================================
# 交易查询 (Transactions)
# ==========================================================

@router.get("/transactions")
async def list_transactions(
    days: int = Query(7, ge=1, le=365, description="查询最近几天的数据"),
    marketplace_id: Optional[str] = Query(None, description="市场ID过滤"),
    related_identifier_name: Optional[str] = Query(
        None,
        description="关联标识符名称 (ORDER_ID, FINANCIAL_EVENT_GROUP_ID)"
    ),
    related_identifier_value: Optional[str] = Query(None, description="关联标识符值"),
    max_results: int = Query(100, ge=1, le=100, description="最大返回数量"),
    next_token: Optional[str] = Query(None, description="分页令牌"),
):
    """
    获取交易列表
    
    这是较新的 Transactions API，提供更结构化的交易数据。
    
    - **days**: 查询最近几天的数据
    - **marketplace_id**: 市场ID过滤
    - **related_identifier_name**: 关联标识符名称
    - **related_identifier_value**: 关联标识符值
    """
    try:
        end_time = datetime.utcnow()
        start_time = end_time - timedelta(days=days)
        
        result = await amazon_finances_client.list_transactions(
            posted_after=start_time,
            posted_before=end_time,
            marketplace_id=marketplace_id,
            related_identifier_name=related_identifier_name,
            related_identifier_value=related_identifier_value,
            max_results=max_results,
            next_token=next_token,
        )
        
        transactions = result.get("transactions", [])
        
        return {
            "success": True,
            "message": f"获取到 {len(transactions)} 笔交易",
            "data": result,
            "total": len(transactions),
            "next_token": result.get("nextToken"),
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取交易失败: {str(e)}"
        )


# ==========================================================
# 灵犀集成专用接口
# ==========================================================

@router.get("/orders/{order_id}/profit")
async def get_order_profit_summary(order_id: str):
    """
    获取订单利润摘要 (灵犀集成专用)
    
    返回订单的收入、费用、利润等关键指标，便于灵犀进行利润分析。
    
    返回结构:
    ```json
    {
        "order_id": "...",
        "revenue": {
            "product_charges": 100.00,
            "shipping_charges": 10.00,
            "total": 110.00
        },
        "fees": {
            "fba_fees": 15.00,
            "commission": 15.00,
            "other": 5.00,
            "total": 35.00
        },
        "profit": 75.00,
        "profit_margin": 68.18,
        "currency": "USD"
    }
    ```
    """
    try:
        result = await amazon_finances_client.get_order_profit_summary(order_id)
        
        return {
            "success": True,
            "data": result,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取订单利润摘要失败: {str(e)}"
        )


@router.get("/daily-summary")
async def get_daily_financial_summary(
    date: str = Query(..., description="日期 (YYYY-MM-DD)"),
):
    """
    获取每日财务摘要 (灵犀集成专用)
    
    返回指定日期的财务汇总数据，用于日报生成和趋势分析。
    
    返回结构:
    ```json
    {
        "date": "2024-03-01",
        "orders_count": 50,
        "total_revenue": 5000.00,
        "total_fees": 1500.00,
        "total_profit": 3500.00,
        "avg_order_value": 100.00,
        "refund_amount": 200.00
    }
    ```
    """
    try:
        parsed_date = datetime.strptime(date, "%Y-%m-%d")
        
        result = await amazon_finances_client.get_daily_financial_summary(parsed_date)
        
        return {
            "success": True,
            "data": result,
        }
    
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="日期格式错误，请使用 YYYY-MM-DD 格式"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取每日财务摘要失败: {str(e)}"
        )


# ==========================================================
# 财务健康检查
# ==========================================================

@router.get("/health")
async def finances_health_check():
    """财务 API 健康检查"""
    try:
        # 尝试获取最近1天的交易
        end_time = datetime.utcnow()
        start_time = end_time - timedelta(days=1)
        
        result = await amazon_finances_client.list_transactions(
            posted_after=start_time,
            posted_before=end_time,
            max_results=1,
        )
        
        return {
            "success": True,
            "status": "healthy",
            "message": "Finances API 连接正常",
            "data": {
                "transactions_available": len(result.get("transactions", [])) > 0,
            }
        }
    
    except Exception as e:
        return {
            "success": False,
            "status": "unhealthy",
            "message": f"Finances API 连接异常: {str(e)}"
        }
