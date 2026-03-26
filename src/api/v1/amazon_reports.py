"""
Amazon SP-API 路由 - Reports API
报告管理接口
"""
from datetime import datetime, timedelta
from typing import Optional

from fastapi import APIRouter, HTTPException, Query, status

from adapters.amazon.sp_api import amazon_client

router = APIRouter()


@router.post("/")
async def create_report(
    report_type: str = Query(..., description="报告类型"),
    days: int = Query(7, ge=1, le=90, description="查询最近几天的数据"),
):
    """
    创建报告任务
    
    常用报告类型:
    - `GET_MERCHANT_LISTINGS_ALL_DATA`: 所有商品列表
    - `GET_FBA_INVENTORY_PLANNING_DATA`: FBA库存计划
    - `GET_FLAT_FILE_ALL_ORDERS_DATA_BY_ORDER_DATE_GENERAL`: 订单数据
    - `GET_AMAZON_FULFILLED_SHIPMENTS_DATA_GENERAL`: FBA发货数据
    - `GET_V2_SETTLEMENT_REPORT_DATA_FLAT_FILE`: 结算报告
    - `GET_BRAND_ANALYTICS_SEARCH_TERMS_REPORT`: 品牌分析搜索词
    
    返回报告ID，用于后续查询报告状态
    """
    try:
        end_time = datetime.utcnow()
        start_time = end_time - timedelta(days=days)
        
        report = await amazon_client.create_report(
            report_type=report_type,
            data_start_time=start_time,
            data_end_time=end_time,
        )
        
        return {
            "success": True,
            "message": "报告任务已创建",
            "report_id": report.get("reportId"),
            "data": report,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"创建报告失败: {str(e)}"
        )


@router.get("/{report_id}")
async def get_report_status(report_id: str):
    """
    获取报告状态
    
    状态说明:
    - `IN_QUEUE`: 排队中
    - `IN_PROGRESS`: 处理中
    - `DONE`: 完成
    - `CANCELLED`: 已取消
    - `FATAL`: 失败
    """
    try:
        report = await amazon_client.get_report(report_id)
        
        response = {
            "success": True,
            "report_id": report_id,
            "status": report.get("processingStatus"),
            "data": report,
        }
        
        # 如果报告已完成，包含文档信息
        if report.get("processingStatus") == "DONE":
            response["message"] = "报告已完成，可下载"
            response["document_id"] = report.get("reportDocumentId")
        else:
            response["message"] = f"报告状态: {report.get('processingStatus')}"
        
        return response
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取报告状态失败: {str(e)}"
        )


@router.get("/{report_id}/download")
async def download_report(report_id: str):
    """
    下载报告内容
    
    返回报告的原始内容（CSV或XML格式）
    """
    try:
        # 先获取报告状态
        report = await amazon_client.get_report(report_id)
        
        if report.get("processingStatus") != "DONE":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"报告尚未完成，当前状态: {report.get('processingStatus')}"
            )
        
        document_id = report.get("reportDocumentId")
        if not document_id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="报告文档ID不存在"
            )
        
        # 下载报告内容
        content = await amazon_client.download_report(document_id)
        
        return {
            "success": True,
            "report_id": report_id,
            "document_id": document_id,
            "content": content[:5000] if len(content) > 5000 else content,  # 限制返回大小
            "content_truncated": len(content) > 5000,
            "total_length": len(content),
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"下载报告失败: {str(e)}"
        )
