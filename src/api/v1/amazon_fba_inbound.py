"""
Amazon FBA Inbound API 路由
入库货件管理接口

灵犀集成: 自动补货、发货流程自动化
"""
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, HTTPException, Query, status

from adapters.amazon.fba_inbound_api import fba_inbound_client

router = APIRouter()


# ==========================================================
# 入库计划管理 (Inbound Plans)
# ==========================================================

@router.post("/plans")
async def create_inbound_plan(
    source_address: Dict[str, Any],
    items: List[Dict[str, Any]],
    destination_marketplace: str = Query("ATVPDKIKX0DER", description="目标市场"),
    label_owner: str = Query("SELLER", description="标签所有者"),
):
    """
    创建入库计划
    
    请求体示例:
    ```json
    {
        "source_address": {
            "name": "My Warehouse",
            "addressLine1": "123 Main St",
            "city": "Los Angeles",
            "stateOrProvinceCode": "CA",
            "postalCode": "90001",
            "countryCode": "US"
        },
        "items": [
            {
                "msku": "SKU001",
                "quantity": 100,
                "labelOwner": "SELLER",
                "prepOwner": "NONE"
            }
        ]
    }
    ```
    """
    try:
        result = await fba_inbound_client.create_inbound_plan(
            source_address=source_address,
            items=items,
            destination_marketplace=destination_marketplace,
            label_owner=label_owner,
        )
        
        return {
            "success": True,
            "message": "入库计划已创建",
            "data": result,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"创建入库计划失败: {str(e)}"
        )


@router.get("/plans/{inbound_plan_id}")
async def get_inbound_plan(inbound_plan_id: str):
    """获取入库计划详情"""
    try:
        result = await fba_inbound_client.get_inbound_plan(inbound_plan_id)
        
        return {
            "success": True,
            "data": result,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取入库计划失败: {str(e)}"
        )


@router.get("/plans")
async def list_inbound_plans(
    status: Optional[str] = Query(None, description="状态过滤 (ACTIVE, VOIDED, SHIPPED, CLOSED)"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量"),
    pagination_token: Optional[str] = Query(None, description="分页令牌"),
):
    """获取入库计划列表"""
    try:
        result = await fba_inbound_client.list_inbound_plans(
            status=status,
            page_size=page_size,
            pagination_token=pagination_token,
        )
        
        return {
            "success": True,
            "data": result,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取入库计划列表失败: {str(e)}"
        )


@router.put("/plans/{inbound_plan_id}/cancellation")
async def cancel_inbound_plan(inbound_plan_id: str):
    """取消入库计划"""
    try:
        result = await fba_inbound_client.cancel_inbound_plan(inbound_plan_id)
        
        return {
            "success": True,
            "message": "入库计划已取消",
            "data": result,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"取消入库计划失败: {str(e)}"
        )


# ==========================================================
# 货件管理 (Shipments)
# ==========================================================

@router.get("/plans/{inbound_plan_id}/shipments")
async def list_shipments(
    inbound_plan_id: str,
    page_size: int = Query(10, ge=1, le=100, description="每页数量"),
    pagination_token: Optional[str] = Query(None, description="分页令牌"),
):
    """获取货件列表"""
    try:
        result = await fba_inbound_client.list_shipments(
            inbound_plan_id=inbound_plan_id,
            page_size=page_size,
            pagination_token=pagination_token,
        )
        
        return {
            "success": True,
            "data": result,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取货件列表失败: {str(e)}"
        )


@router.get("/plans/{inbound_plan_id}/shipments/{shipment_id}")
async def get_shipment(inbound_plan_id: str, shipment_id: str):
    """获取货件详情"""
    try:
        result = await fba_inbound_client.get_shipment(
            inbound_plan_id=inbound_plan_id,
            shipment_id=shipment_id,
        )
        
        return {
            "success": True,
            "data": result,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取货件详情失败: {str(e)}"
        )


@router.patch("/plans/{inbound_plan_id}/shipments/{shipment_id}/tracking")
async def update_shipment_tracking(
    inbound_plan_id: str,
    shipment_id: str,
    tracking_details: Dict[str, Any],
):
    """
    更新货件物流跟踪信息
    
    请求体示例:
    ```json
    {
        "trackingId": "1Z999AA10123456784",
        "carrierName": "UPS"
    }
    ```
    """
    try:
        result = await fba_inbound_client.update_shipment_tracking_details(
            inbound_plan_id=inbound_plan_id,
            shipment_id=shipment_id,
            tracking_details=tracking_details,
        )
        
        return {
            "success": True,
            "message": "跟踪信息已更新",
            "data": result,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"更新跟踪信息失败: {str(e)}"
        )


@router.put("/plans/{inbound_plan_id}/shipments/{shipment_id}/confirmation")
async def confirm_shipment(inbound_plan_id: str, shipment_id: str):
    """确认货件"""
    try:
        result = await fba_inbound_client.confirm_shipment(
            inbound_plan_id=inbound_plan_id,
            shipment_id=shipment_id,
        )
        
        return {
            "success": True,
            "message": "货件已确认",
            "data": result,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"确认货件失败: {str(e)}"
        )


# ==========================================================
# 放置选项管理 (Placement Options)
# ==========================================================

@router.post("/plans/{inbound_plan_id}/placement-options")
async def generate_placement_options(inbound_plan_id: str):
    """
    生成放置选项
    
    生成不同的分仓方案供选择。
    """
    try:
        result = await fba_inbound_client.generate_placement_options(inbound_plan_id)
        
        return {
            "success": True,
            "message": "放置选项生成任务已创建",
            "data": result,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"生成放置选项失败: {str(e)}"
        )


@router.get("/plans/{inbound_plan_id}/placement-options")
async def list_placement_options(
    inbound_plan_id: str,
    page_size: int = Query(10, ge=1, le=100, description="每页数量"),
    pagination_token: Optional[str] = Query(None, description="分页令牌"),
):
    """获取放置选项列表"""
    try:
        result = await fba_inbound_client.list_placement_options(
            inbound_plan_id=inbound_plan_id,
            page_size=page_size,
            pagination_token=pagination_token,
        )
        
        return {
            "success": True,
            "data": result,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取放置选项失败: {str(e)}"
        )


@router.post("/plans/{inbound_plan_id}/placement-options/confirmation")
async def confirm_placement_option(
    inbound_plan_id: str,
    placement_option_id: str,
):
    """确认放置选项"""
    try:
        result = await fba_inbound_client.confirm_placement_option(
            inbound_plan_id=inbound_plan_id,
            placement_option_id=placement_option_id,
        )
        
        return {
            "success": True,
            "message": "放置选项已确认",
            "data": result,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"确认放置选项失败: {str(e)}"
        )


# ==========================================================
# 运输选项管理 (Transportation Options)
# ==========================================================

@router.post("/plans/{inbound_plan_id}/transportation-options")
async def generate_transportation_options(
    inbound_plan_id: str,
    placement_option_id: str,
):
    """生成运输选项"""
    try:
        result = await fba_inbound_client.generate_transportation_options(
            inbound_plan_id=inbound_plan_id,
            placement_option_id=placement_option_id,
        )
        
        return {
            "success": True,
            "message": "运输选项生成任务已创建",
            "data": result,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"生成运输选项失败: {str(e)}"
        )


@router.get("/plans/{inbound_plan_id}/transportation-options")
async def list_transportation_options(
    inbound_plan_id: str,
    page_size: int = Query(10, ge=1, le=100, description="每页数量"),
    pagination_token: Optional[str] = Query(None, description="分页令牌"),
):
    """获取运输选项列表"""
    try:
        result = await fba_inbound_client.list_transportation_options(
            inbound_plan_id=inbound_plan_id,
            page_size=page_size,
            pagination_token=pagination_token,
        )
        
        return {
            "success": True,
            "data": result,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取运输选项失败: {str(e)}"
        )


@router.post("/plans/{inbound_plan_id}/transportation-options/confirmation")
async def confirm_transportation_options(
    inbound_plan_id: str,
    shipment_transportation_configurations: List[Dict[str, Any]],
):
    """
    确认运输选项
    
    请求体示例:
    ```json
    [
        {
            "shipmentId": "shipment-1",
            "transportationOptionId": "option-1"
        }
    ]
    ```
    """
    try:
        result = await fba_inbound_client.confirm_transportation_options(
            inbound_plan_id=inbound_plan_id,
            shipment_transportation_configurations=shipment_transportation_configurations,
        )
        
        return {
            "success": True,
            "message": "运输选项已确认",
            "data": result,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"确认运输选项失败: {str(e)}"
        )


# ==========================================================
# 标签和文档 (Labels & Documents)
# ==========================================================

@router.get("/plans/{inbound_plan_id}/shipments/{shipment_id}/labels")
async def get_labels(
    inbound_plan_id: str,
    shipment_id: str,
    label_type: str = Query("BARCODE_2D", description="标签类型 (BARCODE_2D, UNIQUE, PALLET)"),
    page_type: str = Query("A4", description="页面类型 (A4, LETTER, THERMAL)"),
    number_of_labels: int = Query(1, ge=1, le=1000, description="标签数量"),
):
    """
    获取货件标签
    
    返回 PDF 格式的货件标签。
    """
    try:
        pdf_content = await fba_inbound_client.get_labels(
            inbound_plan_id=inbound_plan_id,
            shipment_id=shipment_id,
            label_type=label_type,
            page_type=page_type,
            number_of_labels=number_of_labels,
        )
        
        from fastapi.responses import Response
        return Response(
            content=pdf_content,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"attachment; filename=labels_{shipment_id}.pdf"
            },
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取标签失败: {str(e)}"
        )


@router.get("/plans/{inbound_plan_id}/shipments/{shipment_id}/bill-of-lading")
async def get_bill_of_lading(inbound_plan_id: str, shipment_id: str):
    """
    获取提货单 (Bill of Lading)
    
    用于卡车运输的提货单。
    """
    try:
        pdf_content = await fba_inbound_client.get_bill_of_lading(
            inbound_plan_id=inbound_plan_id,
            shipment_id=shipment_id,
        )
        
        from fastapi.responses import Response
        return Response(
            content=pdf_content,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"attachment; filename=bill_of_lading_{shipment_id}.pdf"
            },
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取提货单失败: {str(e)}"
        )


# ==========================================================
# 操作状态查询 (Operation Status)
# ==========================================================

@router.get("/operations/{operation_id}")
async def get_operation_status(operation_id: str):
    """
    获取异步操作状态
    
    用于查询 createInboundPlan、generatePlacementOptions 等异步操作的处理状态。
    """
    try:
        result = await fba_inbound_client.get_operation_status(operation_id)
        
        return {
            "success": True,
            "data": result,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取操作状态失败: {str(e)}"
        )


# ==========================================================
# 灵犀集成专用接口
# ==========================================================

@router.post("/plans/simple")
async def create_simple_inbound_plan(
    items: List[Dict[str, Any]],
    source_address: Optional[Dict[str, Any]] = None,
):
    """
    创建简化入库计划 (灵犀专用)
    
    简化版本，自动填充默认配置。
    
    请求体示例:
    ```json
    [
        {"msku": "SKU001", "quantity": 100},
        {"msku": "SKU002", "quantity": 50}
    ]
    ```
    """
    try:
        result = await fba_inbound_client.create_simple_inbound_plan(
            items=items,
            source_address=source_address,
        )
        
        return {
            "success": True,
            "message": "简化入库计划已创建",
            "data": result,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"创建简化入库计划失败: {str(e)}"
        )


@router.get("/plans/{inbound_plan_id}/summary")
async def get_shipment_summary(inbound_plan_id: str):
    """
    获取入库计划摘要 (灵犀专用)
    
    返回货件概况，便于快速了解入库状态。
    """
    try:
        result = await fba_inbound_client.get_shipment_summary(inbound_plan_id)
        
        return {
            "success": True,
            "data": result,
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取摘要失败: {str(e)}"
        )
