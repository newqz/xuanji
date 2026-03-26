"""
Amazon Finances API 适配器
财务数据查询与交易记录管理

灵犀集成点:
- 提供标准化财务数据模型，便于利润分析
- 支持时间范围查询，用于财务报表生成
- 退款、费用明细可用于成本核算

官方文档: https://developer-docs.amazon.com/sp-api/docs/finances-api-reference
"""
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional
from enum import Enum

import httpx

from config.settings import settings
from models.schemas import PlatformType


class TransactionType(str, Enum):
    """交易类型"""
    ORDER = "Order"
    REFUND = "Refund"
    FEE = "Fee"
    ADJUSTMENT = "Adjustment"
    TRANSFER = "Transfer"
    LOAN = "Loan"
    SERVICE_FEE = "ServiceFee"


class FinancialEventType(str, Enum):
    """财务事件类型"""
    PRODUCT_CHARGES = "ProductCharges"
    SHIPPING_CHARGES = "ShippingCharges"
    FBA_FEES = "FBAFees"
    COMMISSION = "Commission"
    REFUND = "Refund"
    ADJUSTMENT = "Adjustment"
    SERVICE_FEE = "ServiceFee"
    TRANSFER = "Transfer"
    LOAN = "Loan"


class AmazonFinancesAPI:
    """
    Amazon Finances API 客户端
    
    核心功能:
    - 财务事件查询 (按订单、按时间、按事件组)
    - 交易记录查询
    - 退款管理
    - 费用明细分析
    """
    
    BASE_URL = "https://sellingpartnerapi-na.amazon.com"
    
    def __init__(self, marketplace: str = "ATVPDKIKX0DER", region: str = "NA"):
        self.marketplace = marketplace
        self.region = region
        self.base_url = self._get_base_url(region)
        
        # 复用 SP-API 的认证
        from adapters.amazon.sp_api import AmazonAuth
        self.auth = AmazonAuth()
    
    def _get_base_url(self, region: str) -> str:
        """获取区域端点"""
        endpoints = {
            "NA": "https://sellingpartnerapi-na.amazon.com",
            "EU": "https://sellingpartnerapi-eu.amazon.com",
            "FE": "https://sellingpartnerapi-fe.amazon.com",
        }
        return endpoints.get(region, endpoints["NA"])
    
    async def _get_headers(self) -> Dict[str, str]:
        """获取请求头"""
        access_token = await self.auth.get_access_token()
        return {
            "x-amz-access-token": access_token,
            "Content-Type": "application/json",
        }
    
    # ==========================================================
    # 1. 财务事件组查询 (Financial Event Groups)
    # ==========================================================
    
    async def list_financial_event_groups(
        self,
        max_results: int = 100,
        posted_after: Optional[datetime] = None,
        posted_before: Optional[datetime] = None,
        next_token: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        获取财务事件组列表
        
        财务事件组是按结算周期分组的财务数据集合。
        每个组包含一段时间内的所有交易和费用。
        
        Args:
            max_results: 最大返回数量 (1-100)
            posted_after: 开始时间
            posted_before: 结束时间
            next_token: 分页令牌
            
        Returns:
            {
                "payload": {
                    "financialEventGroupList": [...],
                    "nextToken": "..."
                }
            }
        """
        headers = await self._get_headers()
        
        params: Dict[str, Any] = {
            "MaxResultsPerPage": min(max_results, 100),
        }
        
        if posted_after:
            params["FinancialEventGroupStartedAfter"] = posted_after.isoformat()
        if posted_before:
            params["FinancialEventGroupStartedBefore"] = posted_before.isoformat()
        if next_token:
            params["NextToken"] = next_token
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/finances/v0/financialEventGroups",
                headers=headers,
                params=params,
            )
            response.raise_for_status()
            return response.json()
    
    async def get_financial_event_group(
        self,
        event_group_id: str,
        max_results: int = 100,
        next_token: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        获取指定财务事件组的详细事件
        
        Args:
            event_group_id: 财务事件组 ID
            max_results: 最大返回数量
            next_token: 分页令牌
        """
        headers = await self._get_headers()
        
        params: Dict[str, Any] = {
            "MaxResultsPerPage": min(max_results, 100),
        }
        if next_token:
            params["NextToken"] = next_token
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/finances/v0/financialEventGroups/{event_group_id}/financialEvents",
                headers=headers,
                params=params,
            )
            response.raise_for_status()
            return response.json()
    
    # ==========================================================
    # 2. 财务事件查询 (Financial Events)
    # ==========================================================
    
    async def list_financial_events(
        self,
        posted_after: Optional[datetime] = None,
        posted_before: Optional[datetime] = None,
        max_results: int = 100,
        next_token: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        获取财务事件列表
        
        可获取所有类型的财务事件:
        - 订单付款 (ProductCharges)
        - 运费 (ShippingCharges)
        - FBA 费用 (FBAFees)
        - 佣金 (Commission)
        - 退款 (Refund)
        - 调整 (Adjustment)
        - 服务费 (ServiceFee)
        - 转账 (Transfer)
        - 贷款 (Loan)
        
        Args:
            posted_after: 事件发生后开始时间
            posted_before: 事件发生前结束时间
            max_results: 最大返回数量
            next_token: 分页令牌
        """
        headers = await self._get_headers()
        
        params: Dict[str, Any] = {
            "MaxResultsPerPage": min(max_results, 100),
        }
        
        if posted_after:
            params["PostedAfter"] = posted_after.isoformat()
        if posted_before:
            params["PostedBefore"] = posted_before.isoformat()
        if next_token:
            params["NextToken"] = next_token
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/finances/v0/financialEvents",
                headers=headers,
                params=params,
            )
            response.raise_for_status()
            return response.json()
    
    async def list_financial_events_by_order(
        self,
        order_id: str,
        max_results: int = 100,
        next_token: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        获取指定订单的财务事件
        
        Args:
            order_id: Amazon 订单 ID
            max_results: 最大返回数量
            next_token: 分页令牌
        """
        headers = await self._get_headers()
        
        params: Dict[str, Any] = {
            "MaxResultsPerPage": min(max_results, 100),
        }
        if next_token:
            params["NextToken"] = next_token
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/finances/v0/orders/{order_id}/financialEvents",
                headers=headers,
                params=params,
            )
            response.raise_for_status()
            return response.json()
    
    # ==========================================================
    # 3. 交易查询 (Transactions) - 较新 API
    # ==========================================================
    
    async def list_transactions(
        self,
        posted_after: Optional[datetime] = None,
        posted_before: Optional[datetime] = None,
        marketplace_id: Optional[str] = None,
        related_identifier_name: Optional[str] = None,
        related_identifier_value: Optional[str] = None,
        max_results: int = 100,
        next_token: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        获取交易列表 (Transactions API)
        
        这是较新的 API，提供更结构化的交易数据。
        支持按多种条件过滤:
        - 时间范围
        - 市场
        - 关联标识符 (订单号、事件组ID等)
        
        Args:
            posted_after: 开始时间
            posted_before: 结束时间
            marketplace_id: 市场 ID
            related_identifier_name: 关联标识符名称 (ORDER_ID, FINANCIAL_EVENT_GROUP_ID 等)
            related_identifier_value: 关联标识符值
            max_results: 最大返回数量 (最大 100)
            next_token: 分页令牌
        """
        headers = await self._get_headers()
        
        params: Dict[str, Any] = {
            "maxResults": min(max_results, 100),
        }
        
        if posted_after:
            params["postedAfter"] = posted_after.isoformat()
        if posted_before:
            params["postedBefore"] = posted_before.isoformat()
        if marketplace_id:
            params["marketplaceId"] = marketplace_id
        if related_identifier_name:
            params["relatedIdentifierName"] = related_identifier_name
        if related_identifier_value:
            params["relatedIdentifierValue"] = related_identifier_value
        if next_token:
            params["nextToken"] = next_token
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/finances/2024-06-19/transactions",
                headers=headers,
                params=params,
            )
            response.raise_for_status()
            return response.json()
    
    # ==========================================================
    # 4. 灵犀集成友好方法
    # ==========================================================
    
    async def get_order_profit_summary(
        self,
        order_id: str,
    ) -> Dict[str, Any]:
        """
        获取订单利润摘要 (灵犀集成专用)
        
        返回订单的收入、费用、利润等关键指标。
        便于灵犀进行利润分析和决策。
        
        Returns:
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
        """
        events = await self.list_financial_events_by_order(order_id)
        
        # 解析财务事件，计算收入和费用
        revenue = {"product_charges": 0.0, "shipping_charges": 0.0, "total": 0.0}
        fees = {"fba_fees": 0.0, "commission": 0.0, "other": 0.0, "total": 0.0}
        
        payload = events.get("payload", {})
        
        # 处理各类财务事件
        for event_type, event_data in payload.items():
            if not isinstance(event_data, list):
                continue
                
            for event in event_data:
                if event_type == "shipmentEventList":
                    # 订单发货事件 - 收入
                    for item in event.get("shipmentItemList", []):
                        revenue["product_charges"] += float(item.get("itemChargeList", [{}])[0].get("chargeAmount", {}).get("currencyAmount", 0))
                        revenue["shipping_charges"] += float(item.get("itemChargeList", [{}])[0].get("chargeAmount", {}).get("currencyAmount", 0))
                
                elif event_type == "refundEventList":
                    # 退款事件
                    for item in event.get("shipmentItemAdjustmentList", []):
                        revenue["product_charges"] -= float(item.get("itemChargeAdjustmentList", [{}])[0].get("chargeAmount", {}).get("currencyAmount", 0))
                
                elif event_type == "serviceFeeEventList":
                    # 服务费
                    fees["other"] += float(event.get("feeList", [{}])[0].get("feeAmount", {}).get("currencyAmount", 0))
        
        revenue["total"] = revenue["product_charges"] + revenue["shipping_charges"]
        fees["total"] = fees["fba_fees"] + fees["commission"] + fees["other"]
        
        profit = revenue["total"] - fees["total"]
        profit_margin = (profit / revenue["total"] * 100) if revenue["total"] > 0 else 0
        
        return {
            "order_id": order_id,
            "revenue": revenue,
            "fees": fees,
            "profit": round(profit, 2),
            "profit_margin": round(profit_margin, 2),
            "currency": "USD",  # TODO: 从事件中提取
        }
    
    async def get_daily_financial_summary(
        self,
        date: datetime,
    ) -> Dict[str, Any]:
        """
        获取每日财务摘要 (灵犀集成专用)
        
        Args:
            date: 日期
            
        Returns:
            {
                "date": "2024-03-01",
                "orders_count": 50,
                "total_revenue": 5000.00,
                "total_fees": 1500.00,
                "total_profit": 3500.00,
                "avg_order_value": 100.00,
                "refund_amount": 200.00
            }
        """
        start_time = date.replace(hour=0, minute=0, second=0, microsecond=0)
        end_time = start_time + timedelta(days=1)
        
        transactions = await self.list_transactions(
            posted_after=start_time,
            posted_before=end_time,
        )
        
        # 汇总交易数据
        total_revenue = 0.0
        total_fees = 0.0
        refund_amount = 0.0
        orders_count = 0
        
        for transaction in transactions.get("transactions", []):
            amount = float(transaction.get("transactionAmount", {}).get("amount", 0))
            type_ = transaction.get("transactionType", "")
            
            if type_ in ["Order", "Refund"]:
                if amount > 0:
                    total_revenue += amount
                    orders_count += 1
                else:
                    refund_amount += abs(amount)
            elif type_ in ["Fee", "ServiceFee"]:
                total_fees += abs(amount)
        
        total_profit = total_revenue - total_fees - refund_amount
        avg_order_value = total_revenue / orders_count if orders_count > 0 else 0
        
        return {
            "date": date.strftime("%Y-%m-%d"),
            "orders_count": orders_count,
            "total_revenue": round(total_revenue, 2),
            "total_fees": round(total_fees, 2),
            "total_profit": round(total_profit, 2),
            "avg_order_value": round(avg_order_value, 2),
            "refund_amount": round(refund_amount, 2),
        }


# 全局 Finances API 客户端实例
amazon_finances_client = AmazonFinancesAPI()
