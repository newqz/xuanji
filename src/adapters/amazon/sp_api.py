#!/usr/bin/env python3
"""
Amazon SP-API 完整适配器 - 扩展版本
包含: Catalog, Pricing, Reports, A+ Content, Listings 等API

开发顺序（从易到难）:
1. Catalog Items API - 产品目录查询 ⭐ 当前开发
2. Reports API - 报告管理
3. Pricing API - 价格查询
4. Listings Items API - 产品列表管理
5. A+ Content API - A+内容管理
6. Feeds API - 批量数据上传
7. Notifications API - 通知订阅
8. Brand Analytics - 品牌分析
9. Advertising API - 广告管理（独立系统）

官方文档: https://developer-docs.amazon.com/sp-api/
"""
import asyncio
from datetime import datetime, timedelta
from functools import wraps
from typing import Any, Dict, List, Optional, Union
from enum import Enum

import httpx
from httpx import HTTPStatusError

from config.settings import settings
from models.schemas import Inventory, Order, OrderItem, OrderStatus, PlatformType
from .rate_limiter import RateLimiter


class AmazonMarketplace(str, Enum):
    """Amazon 市场ID"""
    US = "ATVPDKIKX0DER"  # 美国
    CA = "A2EUQ1WTGCTBG2"  # 加拿大
    MX = "A1AM78C64UM0Y8"  # 墨西哥
    UK = "A1F83G8C2ARO7P"  # 英国
    DE = "A1PA6795UKMFR9"  # 德国
    FR = "A13V1IB3VIYZZH"  # 法国
    IT = "APJ6JRA9NG5V4"   # 意大利
    ES = "A1RKKUPIHCS9HS"  # 西班牙
    JP = "A1VC38T7YXB528"  # 日本
    AU = "A39IBJ37TRP1C6"  # 澳大利亚
    IN = "A21TJRUUN4KGV"   # 印度
    BR = "A2Q3Y263D00KWC"  # 巴西
    AE = "A2VIGQ35RCS4UG"  # 阿联酋


class AmazonAuth:
    """Amazon LWA (Login with Amazon) 认证 - 线程安全版

    注意: 自2023年10月2日起，SP-API不再需要AWS IAM或AWS Signature V4
    只需要LWA Access Token即可调用API
    参考: https://developer-docs.amazon.com/sp-api/changelog/sp-api-will-no-longer-require-aws-iam-or-aws-signature-version-4
    """

    TOKEN_ENDPOINT = "https://api.amazon.com/auth/o2/token"

    def __init__(self):
        self.client_id = settings.AMAZON_CLIENT_ID
        self.client_secret = settings.AMAZON_CLIENT_SECRET
        self.refresh_token = settings.AMAZON_REFRESH_TOKEN
        self._access_token: Optional[str] = None
        self._token_expires: Optional[datetime] = None
        self._lock = asyncio.Lock()

    async def get_access_token(self) -> str:
        """获取访问令牌（带缓存和并发安全）"""
        async with self._lock:
            # 检查现有 Token 是否有效（提前5分钟过期）
            if self._access_token and self._token_expires:
                if datetime.utcnow() < self._token_expires - timedelta(minutes=5):
                    return self._access_token

            # 刷新 Token
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    self.TOKEN_ENDPOINT,
                    data={
                        "grant_type": "refresh_token",
                        "refresh_token": self.refresh_token,
                        "client_id": self.client_id,
                        "client_secret": self.client_secret,
                    },
                )
                response.raise_for_status()
                data = response.json()

                self._access_token = data["access_token"]
                expires_in = data.get("expires_in", 3600)
                self._token_expires = datetime.utcnow() + timedelta(seconds=expires_in)

                return self._access_token


class AmazonSPAPI:
    """Amazon Selling Partner API 客户端 - 完整版 (生产环境就绪)

    认证方式: 仅使用 LWA (Login with Amazon) Access Token
    自2023年10月2日起，SP-API不再需要AWS IAM或AWS Signature V4
    """

    # SP-API 端点
    ENDPOINTS = {
        "NA": "https://sellingpartnerapi-na.amazon.com",    # 北美
        "EU": "https://sellingpartnerapi-eu.amazon.com",    # 欧洲
        "FE": "https://sellingpartnerapi-fe.amazon.com",    # 远东
    }

    # 沙箱端点 (测试用)
    SANDBOX_ENDPOINTS = {
        "NA": "https://sandbox.sellingpartnerapi-na.amazon.com",
        "EU": "https://sandbox.sellingpartnerapi-eu.amazon.com",
        "FE": "https://sandbox.sellingpartnerapi-fe.amazon.com",
    }

    # 重试配置
    DEFAULT_MAX_RETRIES = 3
    DEFAULT_BASE_DELAY = 1.0

    def __init__(
        self,
        marketplace: str = "ATVPDKIKX0DER",
        region: str = "NA",
        use_sandbox: bool = False
    ):
        self.marketplace = marketplace
        self.region = region
        self.use_sandbox = use_sandbox

        # 从环境变量或配置读取端点
        env_endpoint = getattr(settings, "SP_API_ENDPOINT", None)
        if env_endpoint:
            self.base_url = env_endpoint
        elif use_sandbox:
            self.base_url = self.SANDBOX_ENDPOINTS.get(region, self.SANDBOX_ENDPOINTS["NA"])
        else:
            self.base_url = self.ENDPOINTS.get(region, self.ENDPOINTS["NA"])

        self.auth = AmazonAuth()
        self.rate_limiter = RateLimiter()

    async def _make_request(
        self,
        method: str,
        url: str,
        params: Dict = None,
        json_data: Dict = None,
        max_retries: int = 3,
        base_delay: float = 1.0
    ) -> httpx.Response:
        """执行 HTTP 请求并处理重试逻辑"""
        headers = await self._get_headers()
        last_exception = None

        for attempt in range(max_retries):
            try:
                async with httpx.AsyncClient() as client:
                    if method == "GET":
                        response = await client.get(url, headers=headers, params=params)
                    elif method == "POST":
                        response = await client.post(url, headers=headers, params=params, json=json_data)
                    elif method == "PUT":
                        response = await client.put(url, headers=headers, params=params, json=json_data)
                    elif method == "PATCH":
                        response = await client.patch(url, headers=headers, params=params, json=json_data)
                    elif method == "DELETE":
                        response = await client.delete(url, headers=headers, params=params)
                    else:
                        raise ValueError(f"Unsupported HTTP method: {method}")

                    response.raise_for_status()
                    
                    # 记录限流信息
                    api_name = url.split('/')[-2] if '/' in url else 'unknown'
                    self.rate_limiter.update_from_headers(api_name, dict(response.headers))
                    
                    return response

            except HTTPStatusError as e:
                last_exception = e
                status_code = e.response.status_code

                # 429 限流错误 - 读取 Retry-After 头
                if status_code == 429:
                    retry_after = int(e.response.headers.get('Retry-After', base_delay * (2 ** attempt)))
                    await asyncio.sleep(retry_after)
                    continue

                # 401 Token 过期 - 刷新并重试
                elif status_code == 401:
                    if attempt < max_retries - 1:
                        self.auth._access_token = None
                        headers = await self._get_headers()
                        await asyncio.sleep(base_delay)
                        continue

                # 500, 502, 503, 504 服务器错误 - 可重试
                elif status_code in [500, 502, 503, 504]:
                    if attempt < max_retries - 1:
                        await asyncio.sleep(base_delay * (2 ** attempt))
                        continue

                # 其他错误直接抛出
                raise

        # 重试次数用尽
        raise Exception(f"Max retries ({max_retries}) exceeded: {last_exception}")

    async def _get_headers(self, method: str = "GET", uri: str = "/", body: str = "") -> Dict[str, str]:
        """获取请求头 (SP-API 只需要 LWA Token)

        注意: 自2023年10月2日起，SP-API不再需要AWS IAM或AWS Signature V4
        只需要LWA Access Token即可调用API
        """
        access_token = await self.auth.get_access_token()
        return {
            "x-amz-access-token": access_token,
            "Content-Type": "application/json",
            "Accept": "application/json",
        }

    # ==========================================================
    # 1. Orders API - 订单管理
    # ==========================================================

    async def get_orders(
        self,
        created_after: Optional[datetime] = None,
        created_before: Optional[datetime] = None,
        order_status: Optional[str] = None,
        max_results: int = 100,
    ) -> List[Order]:
        """
        获取订单列表
        https://developer-docs.amazon.com/sp-api/docs/orders-api-v0-reference
        """
        if not created_after:
            created_after = datetime.utcnow() - timedelta(days=7)

        params = {
            "MarketplaceIds": self.marketplace,
            "CreatedAfter": created_after.strftime('%Y-%m-%dT%H:%M:%SZ'),
            "MaxResultsPerPage": min(max_results, 100),
        }

        if created_before:
            params["CreatedBefore"] = created_before.strftime('%Y-%m-%dT%H:%M:%SZ')

        if order_status:
            params["OrderStatuses"] = order_status

        response = await self._make_request(
            "GET",
            f"{self.base_url}/orders/v0/orders",
            params=params
        )
        data = response.json()

        orders = []
        # SP-API 返回的数据在 payload.Orders 中
        orders_data = data.get("payload", {}).get("Orders", [])
        for order_data in orders_data:
            orders.append(self._transform_order(order_data))

        return orders

    async def get_order_items(self, order_id: str) -> List[OrderItem]:
        """获取订单商品详情"""
        response = await self._make_request(
            "GET",
            f"{self.base_url}/orders/v0/orders/{order_id}/orderItems"
        )
        data = response.json()

        items = []
        # SP-API 返回的数据在 payload.OrderItems 中
        items_data = data.get("payload", {}).get("OrderItems", [])
        for item_data in items_data:
            items.append(self._transform_order_item(item_data))

        return items

    async def get_order(self, order_id: str) -> Optional[Order]:
        """获取单个订单详情"""
        try:
            response = await self._make_request(
                "GET",
                f"{self.base_url}/orders/v0/orders/{order_id}"
            )
        except HTTPStatusError as e:
            if e.response.status_code == 404:
                return None
            raise

        data = response.json()
        order = self._transform_order(data)
        # 同时获取订单商品
        order.items = await self.get_order_items(order_id)
        return order

    # ==========================================================
    # 2. FBA Inventory API - 库存管理
    # ==========================================================

    async def get_inventory(self, sku_list: Optional[List[str]] = None, 
                           granularity_type: str = "Marketplace") -> List[Inventory]:
        """
        获取FBA库存信息
        https://developer-docs.amazon.com/sp-api/docs/fba-inventory-api-v1-reference
        
        注意: FBA Inventory API 需要 granularityType 和 granularityId 参数
        当 granularityType 为 Marketplace 时，granularityId 应设置为 marketplaceId
        
        Args:
            sku_list: SKU列表（可选）
            granularity_type: 粒度类型，默认为 "Marketplace"
        """
        params = {
            "details": "true",
            "marketplaceIds": self.marketplace,
            "granularityType": granularity_type,
            "granularityId": self.marketplace,  # 当 granularityType 为 Marketplace 时，granularityId = marketplaceId
        }

        if sku_list:
            params["sellerSkus"] = ",".join(sku_list)

        response = await self._make_request(
            "GET",
            f"{self.base_url}/fba/inventory/v1/summaries",
            params=params
        )
        data = response.json()

        inventory_list = []
        for inv_data in data.get("inventorySummaries", []):
            inventory_list.append(self._transform_inventory(inv_data))

        return inventory_list

    # ==========================================================
    # 3. Catalog Items API - 产品目录 (⭐ 新增)
    # ==========================================================

    async def get_catalog_item(self, asin: str, included_data: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        获取产品目录详情
        https://developer-docs.amazon.com/sp-api/docs/catalog-items-api-v2022-04-01-reference

        Args:
            asin: Amazon产品标识符
            included_data: 包含的数据类型，如 ["summaries", "attributes", "images", "salesRanks"]
        """
        headers = await self._get_headers()

        params = {
            "marketplaceIds": self.marketplace,
        }

        if included_data:
            params["includedData"] = ",".join(included_data)

        response = await self._make_request(
            "GET",
            f"{self.base_url}/catalog/2022-04-01/items/{asin}",
            params=params
        )
        return response.json()

    async def search_catalog_items(
        self,
        keywords: Optional[str] = None,
        identifiers: Optional[List[str]] = None,
        identifier_type: str = "ASIN",
        included_data: Optional[List[str]] = None,
        max_results: int = 10,
    ) -> List[Dict[str, Any]]:
        """
        搜索产品目录

        Args:
            keywords: 搜索关键词
            identifiers: 标识符列表（如ASIN列表）
            identifier_type: 标识符类型 (ASIN, EAN, GTIN, etc.)
            included_data: 包含的数据类型
            max_results: 最大返回数量
        """
        headers = await self._get_headers()

        params = {
            "marketplaceIds": self.marketplace,
            "pageSize": min(max_results, 20),
        }

        if keywords:
            params["keywords"] = keywords

        if identifiers:
            params["identifiers"] = ",".join(identifiers)
            params["identifierType"] = identifier_type

        if included_data:
            params["includedData"] = ",".join(included_data)

        response = await self._make_request(
            "GET",
            f"{self.base_url}/catalog/2022-04-01/items",
            params=params
        )
        data = response.json()
        return data.get("items", [])

    # ==========================================================
    # 4. Pricing API - 价格查询 (⭐ 新增)
    # ==========================================================

    async def get_competitive_pricing(self, asins: List[str]) -> List[Dict[str, Any]]:
        """
        获取竞争价格信息
        https://developer-docs.amazon.com/sp-api/docs/product-pricing-api-v0-reference
        """
        params = {
            "MarketplaceId": self.marketplace,
            "Asins": ",".join(asins),
            "ItemType": "Asin",
        }

        response = await self._make_request(
            "GET",
            f"{self.base_url}/products/pricing/v0/competitivePrice",
            params=params
        )
        data = response.json()
        return data.get("payload", [])

    async def get_item_offers(self, asin: str, item_condition: str = "New") -> Dict[str, Any]:
        """
        获取商品报价信息（最低价格、购物车价格等）

        Args:
            asin: ASIN
            item_condition: 商品状况 (New, Used, Collectible, Refurbished, Club)
        """
        response = await self._make_request(
            "GET",
            f"{self.base_url}/products/pricing/v0/items/{asin}/offers",
            params={
                "MarketplaceId": self.marketplace,
                "ItemCondition": item_condition,
            }
        )
        return response.json()

    # ==========================================================
    # 5. Reports API - 报告管理 (⭐ 增强)
    # ==========================================================

    async def create_report(
        self,
        report_type: str,
        data_start_time: Optional[datetime] = None,
        data_end_time: Optional[datetime] = None,
        marketplace_ids: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """
        创建报告任务
        https://developer-docs.amazon.com/sp-api/docs/reports-api-v2021-06-30-reference

        常用报告类型:
        - GET_MERCHANT_LISTINGS_ALL_DATA: 所有商品列表
        - GET_FBA_INVENTORY_PLANNING_DATA: FBA库存计划
        - GET_FLAT_FILE_ALL_ORDERS_DATA_BY_ORDER_DATE_GENERAL: 订单数据
        - GET_AMAZON_FULFILLED_SHIPMENTS_DATA_GENERAL: FBA发货数据
        - GET_V2_SETTLEMENT_REPORT_DATA_FLAT_FILE: 结算报告
        - GET_BRAND_ANALYTICS_SEARCH_TERMS_REPORT: 品牌分析搜索词报告
        """
        headers = await self._get_headers()

        body = {
            "reportType": report_type,
            "marketplaceIds": marketplace_ids or [self.marketplace],
        }

        if data_start_time:
            body["dataStartTime"] = data_start_time.isoformat()
        if data_end_time:
            body["dataEndTime"] = data_end_time.isoformat()

        response = await self._make_request(
            "POST",
            f"{self.base_url}/reports/2021-06-30/reports",
            json_data=body
        )
        return response.json()

    async def get_report(self, report_id: str) -> Dict[str, Any]:
        """获取报告状态"""
        response = await self._make_request(
            "GET",
            f"{self.base_url}/reports/2021-06-30/reports/{report_id}"
        )
        return response.json()

    async def get_report_document(self, report_document_id: str) -> Dict[str, Any]:
        """获取报告文档信息（包含下载URL）"""
        response = await self._make_request(
            "GET",
            f"{self.base_url}/reports/2021-06-30/documents/{report_document_id}"
        )
        return response.json()

    async def download_report(self, report_document_id: str) -> str:
        """下载报告内容
        
        注意: 报告下载URL是预签名的S3链接，不需要LWA Token认证
        """
        doc_info = await self.get_report_document(report_document_id)
        download_url = doc_info.get("url")

        if not download_url:
            raise ValueError("No download URL in report document")

        # 报告下载URL是预签名的S3链接，直接使用httpx请求，不需要认证头
        async with httpx.AsyncClient() as client:
            response = await client.get(download_url)
            response.raise_for_status()

            # 检查是否需要解压
            compression_algorithm = doc_info.get("compressionAlgorithm")
            if compression_algorithm == "GZIP":
                import gzip
                return gzip.decompress(response.content).decode("utf-8")

            return response.text

    # ==========================================================
    # 6. Listings Items API - 产品列表管理 (⭐ 新增)
    # ==========================================================

    async def get_listing_item(self, seller_id: str, sku: str) -> Dict[str, Any]:
        """
        获取Listing详情
        https://developer-docs.amazon.com/sp-api/docs/listings-items-api-v2021-08-01-reference
        """
        response = await self._make_request(
            "GET",
            f"{self.base_url}/listings/2021-08-01/items/{seller_id}/{sku}",
            params={"marketplaceIds": self.marketplace}
        )
        return response.json()

    async def put_listing_item(
        self,
        seller_id: str,
        sku: str,
        product_data: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        创建或更新Listing

        Args:
            seller_id: 卖家ID
            sku: 商品SKU
            product_data: 产品数据
        """
        response = await self._make_request(
            "PUT",
            f"{self.base_url}/listings/2021-08-01/items/{seller_id}/{sku}",
            params={"marketplaceIds": self.marketplace},
            json_data=product_data
        )
        return response.json()

    async def delete_listing_item(self, seller_id: str, sku: str) -> Dict[str, Any]:
        """删除Listing"""
        response = await self._make_request(
            "DELETE",
            f"{self.base_url}/listings/2021-08-01/items/{seller_id}/{sku}",
            params={"marketplaceIds": self.marketplace}
        )
        return response.json()

    async def patch_listing_item(
        self,
        seller_id: str,
        sku: str,
        patches: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """
        部分更新Listing (JSON Patch)

        Args:
            patches: JSON Patch 操作列表
                [{"op": "replace", "path": "/attributes/price", "value": 29.99}]
        """
        response = await self._make_request(
            "PATCH",
            f"{self.base_url}/listings/2021-08-01/items/{seller_id}/{sku}",
            params={"marketplaceIds": self.marketplace},
            json_data={"patches": patches}
        )
        return response.json()

    # ==========================================================
    # 7. A+ Content API - A+内容管理 (⭐ 新增)
    # ==========================================================

    async def search_content_documents(
        self,
        marketplace_id: str,
        page_token: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        搜索A+内容文档
        https://developer-docs.amazon.com/sp-api/docs/selling-partner-api-for-a-content-management
        """
        params = {"marketplaceId": marketplace_id}
        if page_token:
            params["pageToken"] = page_token

        response = await self._make_request(
            "GET",
            f"{self.base_url}/aplus/2020-11-01/contentDocuments",
            params=params
        )
        return response.json()

    async def get_content_document(
        self,
        content_reference_key: str,
        marketplace_id: str,
        included_data_set: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """
        获取A+内容文档详情

        Args:
            content_reference_key: 内容引用键
            marketplace_id: 市场ID
            included_data_set: 包含的数据集 ["CONTENTS", "METADATA"]
        """
        params = {"marketplaceId": marketplace_id}
        if included_data_set:
            params["includedDataSet"] = ",".join(included_data_set)

        response = await self._make_request(
            "GET",
            f"{self.base_url}/aplus/2020-11-01/contentDocuments/{content_reference_key}",
            params=params
        )
        return response.json()

    async def create_content_document(
        self,
        marketplace_id: str,
        content_data: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        创建A+内容文档

        content_data 结构:
        {
            "name": "Brand Story",
            "contentType": "EBC",
            "contentModuleList": [...],
            "locale": "en-US"
        }
        """
        response = await self._make_request(
            "POST",
            f"{self.base_url}/aplus/2020-11-01/contentDocuments",
            params={"marketplaceId": marketplace_id},
            json_data=content_data
        )
        return response.json()

    async def update_content_document(
        self,
        content_reference_key: str,
        marketplace_id: str,
        content_data: Dict[str, Any],
    ) -> Dict[str, Any]:
        """更新A+内容文档"""
        response = await self._make_request(
            "POST",
            f"{self.base_url}/aplus/2020-11-01/contentDocuments/{content_reference_key}",
            params={"marketplaceId": marketplace_id},
            json_data=content_data
        )
        return response.json()

    async def list_content_document_asin_relations(
        self,
        content_reference_key: str,
        marketplace_id: str,
    ) -> Dict[str, Any]:
        """获取A+内容与ASIN的关联列表"""
        response = await self._make_request(
            "GET",
            f"{self.base_url}/aplus/2020-11-01/contentAsinRelations",
            params={
                "marketplaceId": marketplace_id,
                "contentReferenceKey": content_reference_key,
            }
        )
        return response.json()

    async def post_content_document_asin_relations(
        self,
        content_reference_key: str,
        marketplace_id: str,
        asin_list: List[str],
    ) -> Dict[str, Any]:
        """
        将A+内容关联到ASIN

        Args:
            asin_list: ASIN列表
        """
        response = await self._make_request(
            "POST",
            f"{self.base_url}/aplus/2020-11-01/contentAsinRelations",
            params={
                "marketplaceId": marketplace_id,
                "contentReferenceKey": content_reference_key,
            },
            json_data={"asinSet": asin_list}
        )
        return response.json()

    # ==========================================================
    # 8. Feeds API - 批量上传 (⭐ 新增)
    # ==========================================================

    async def create_feed_document(self, content_type: str = "text/xml") -> Dict[str, Any]:
        """
        创建Feed文档（获取上传URL）
        https://developer-docs.amazon.com/sp-api/docs/feeds-api-v2021-06-30-reference
        """
        response = await self._make_request(
            "POST",
            f"{self.base_url}/feeds/2021-06-30/documents",
            json_data={"contentType": content_type}
        )
        return response.json()

    async def upload_feed_document(self, upload_url: str, feed_content: str, content_type: str = "text/xml") -> bool:
        """
        上传Feed文档内容

        Args:
            upload_url: 上传URL（从 create_feed_document 获取）
            feed_content: Feed内容
            content_type: 内容类型
        """
        response = await self._make_request(
            "PUT",
            upload_url,
            json_data=feed_content  # 注意: 这里可能需要特殊处理，不使用JSON
        )
        return response.status_code == 200

    async def create_feed(
        self,
        feed_type: str,
        feed_document_id: str,
        marketplace_ids: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """
        创建Feed处理任务

        常用Feed类型:
        - POST_PRODUCT_DATA: 产品数据
        - POST_INVENTORY_AVAILABILITY_DATA: 库存更新
        - POST_PRODUCT_PRICING_DATA: 价格更新
        - POST_PRODUCT_IMAGE_DATA: 产品图片
        - JSON_LISTINGS_FEED: JSON格式Listing（推荐）
        """
        body = {
            "feedType": feed_type,
            "marketplaceIds": marketplace_ids or [self.marketplace],
            "inputFeedDocumentId": feed_document_id,
        }

        response = await self._make_request(
            "POST",
            f"{self.base_url}/feeds/2021-06-30/feeds",
            json_data=body
        )
        return response.json()

    async def get_feed(self, feed_id: str) -> Dict[str, Any]:
        """获取Feed处理状态"""
        response = await self._make_request(
            "GET",
            f"{self.base_url}/feeds/2021-06-30/feeds/{feed_id}"
        )
        return response.json()

    # ==========================================================
    # 9. Notifications API - 通知订阅 (⭐ 新增)
    # ==========================================================

    async def get_destinations(self) -> List[Dict[str, Any]]:
        """获取所有通知目的地"""
        response = await self._make_request(
            "GET",
            f"{self.base_url}/notifications/v1/destinations"
        )
        data = response.json()
        return data.get("payload", [])

    async def get_subscriptions(self, notification_type: str) -> List[Dict[str, Any]]:
        """获取指定类型的订阅列表"""
        response = await self._make_request(
            "GET",
            f"{self.base_url}/notifications/v1/subscriptions/{notification_type}"
        )
        data = response.json()
        return data.get("payload", [])

    # ==========================================================
    # 10. Product Fees API - 费用估算 (⭐ 新增)
    # ==========================================================

    async def get_my_fees_estimate_for_asin(self, asin: str, price: float, currency: str = "USD") -> Dict[str, Any]:
        """
        获取ASIN的费用估算
        https://developer-docs.amazon.com/sp-api/docs/product-fees-api-v0-reference
        """
        body = {
            "FeesEstimateRequest": {
                "MarketplaceId": self.marketplace,
                "IdType": "ASIN",
                "IdValue": asin,
                "PriceToEstimateFees": {
                    "ListingPrice": {
                        "CurrencyCode": currency,
                        "Amount": price,
                    }
                },
            }
        }

        response = await self._make_request(
            "POST",
            f"{self.base_url}/products/fees/v0/items/{asin}/feesEstimate",
            json_data=body
        )
        return response.json()

    # ==========================================================
    # 数据转换方法
    # ==========================================================

    def _transform_order(self, data: Dict[str, Any]) -> Order:
        """转换Amazon订单数据为标准模型"""
        # 状态映射
        status_map = {
            "Pending": OrderStatus.PENDING,
            "Unshipped": OrderStatus.PENDING,
            "PartiallyShipped": OrderStatus.SHIPPED,
            "Shipped": OrderStatus.SHIPPED,
            "InvoiceUnconfirmed": OrderStatus.SHIPPED,
            "Canceled": OrderStatus.CANCELLED,
        }

        # Python 3.6 兼容的日期解析
        purchase_date_str = data.get("PurchaseDate", "")
        try:
            # 处理 ISO 格式日期
            purchase_date_str = purchase_date_str.replace("Z", "")
            # 移除微秒部分
            if "." in purchase_date_str:
                purchase_date_str = purchase_date_str.split(".")[0]
            order_date = datetime.strptime(purchase_date_str, "%Y-%m-%dT%H:%M:%S")
        except:
            order_date = datetime.utcnow()

        return Order(
            order_id=data.get("AmazonOrderId", ""),
            platform=PlatformType.AMAZON,
            marketplace=data.get("MarketplaceId"),
            store_id="amazon_us_01",  # TODO: 从配置获取
            status=status_map.get(data.get("OrderStatus"), OrderStatus.PENDING),
            order_date=order_date,
            buyer_name=data.get("BuyerInfo", {}).get("BuyerName"),
            buyer_email=data.get("BuyerInfo", {}).get("BuyerEmail"),
            items=[],  # 需要单独获取
            subtotal=float(data.get("OrderTotal", {}).get("Amount", 0)),
            shipping=float(data.get("ShippingPrice", {}).get("Amount", 0)),
            tax=float(data.get("TaxPrice", {}).get("Amount", 0)),
            total=float(data.get("OrderTotal", {}).get("Amount", 0)),
            currency=data.get("OrderTotal", {}).get("CurrencyCode", "USD"),
            shipping_address=data.get("ShippingAddress"),
        )

    def _transform_order_item(self, data: Dict[str, Any]) -> OrderItem:
        """转换Amazon订单商品数据"""
        return OrderItem(
            sku=data.get("SellerSKU", ""),
            asin=data.get("ASIN"),
            product_name=data.get("Title", ""),
            quantity=int(data.get("QuantityOrdered", 1)),
            unit_price=float(data.get("ItemPrice", {}).get("Amount", 0)) / max(int(data.get("QuantityOrdered", 1)), 1),
            total_price=float(data.get("ItemPrice", {}).get("Amount", 0)),
        )

    def _transform_inventory(self, data: Dict[str, Any]) -> Inventory:
        """转换Amazon库存数据"""
        return Inventory(
            sku=data.get("sellerSku", ""),
            asin=data.get("asin"),
            platform=PlatformType.AMAZON,
            store_id="amazon_us_01",  # TODO: 从配置获取
            product_name=data.get("productName"),
            quantity_available=int(data.get("inventoryDetails", {}).get("fulfillableQuantity", 0)),
            quantity_inbound=int(data.get("inventoryDetails", {}).get("inboundWorkingQuantity", 0)),
            quantity_reserved=int(data.get("inventoryDetails", {}).get("reservedQuantity", {}).get("totalReservedQuantity", 0)),
            warehouse_id=data.get("warehouseId"),
            condition=data.get("condition", "New"),
        )


# 全局Amazon客户端实例
amazon_client = AmazonSPAPI()
