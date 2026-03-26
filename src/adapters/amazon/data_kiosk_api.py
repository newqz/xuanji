#!/usr/bin/env python3
"""
Amazon SP-API Data Kiosk API 适配器
使用 GraphQL 查询销售和流量数据

官方文档: https://developer-docs.amazon.com/sp-api/docs/data-kiosk-api
"""
import json
from datetime import datetime
from typing import Any, Dict, List, Optional

import httpx

from config.settings import settings


class DataKioskAPI:
    """
    Data Kiosk API - GraphQL 销售数据查询
    
    功能:
    - 提交 GraphQL 查询
    - 获取查询状态和结果
    - 封装常用查询 (by ASIN, by Date)
    
    当前支持的数据集:
    - Analytics_SalesAndTraffic_2024_04_24 (销售和流量数据)
    """
    
    # API 端点
    BASE_URL = "https://sellingpartnerapi-na.amazon.com"
    ENDPOINT = "/dataKiosk/2023-11-01"
    
    # GraphQL Schema 版本
    SCHEMA_VERSION = "2024-04-24"
    
    def __init__(self, marketplace: str = "ATVPDKIKX0DER"):
        self.marketplace = marketplace
        self.auth = self._get_auth()
    
    def _get_auth(self):
        """获取认证信息"""
        # 复用现有的 AmazonAuth
        from adapters.amazon.sp_api import AmazonSPAPI
        client = AmazonSPAPI(marketplace=self.marketplace)
        return client.auth
    
    async def _get_headers(self) -> Dict[str, str]:
        """获取请求头"""
        access_token = await self.auth.get_access_token()
        return {
            "x-amz-access-token": access_token,
            "Content-Type": "application/json",
            "Accept": "application/json",
        }
    
    async def create_query(self, graphql_query: str) -> Dict[str, Any]:
        """
        提交 GraphQL 查询
        
        Args:
            graphql_query: GraphQL 查询语句
            
        Returns:
            包含 queryId 的响应
        """
        headers = await self._get_headers()
        
        body = {
            "query": graphql_query
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.BASE_URL}{self.ENDPOINT}/queries",
                headers=headers,
                json=body
            )
            response.raise_for_status()
            return response.json()
    
    async def get_query(self, query_id: str) -> Dict[str, Any]:
        """
        获取查询状态和结果
        
        Args:
            query_id: 查询ID (从 create_query 返回)
            
        Returns:
            查询状态和结果
            
        状态说明:
            - QUEUED: 排队中
            - PROCESSING: 处理中
            - DONE: 完成
            - CANCELLED: 已取消
            - FATAL: 失败
        """
        headers = await self._get_headers()
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.BASE_URL}{self.ENDPOINT}/queries/{query_id}",
                headers=headers
            )
            response.raise_for_status()
            return response.json()
    
    async def get_query_results(self, query_id: str) -> Dict[str, Any]:
        """
        获取查询结果 (文档URL)
        
        Args:
            query_id: 查询ID
            
        Returns:
            包含结果文档URL的响应
        """
        headers = await self._get_headers()
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.BASE_URL}{self.ENDPOINT}/queries/{query_id}/results",
                headers=headers
            )
            response.raise_for_status()
            return response.json()
    
    async def cancel_query(self, query_id: str) -> None:
        """
        取消查询
        
        Args:
            query_id: 查询ID
        """
        headers = await self._get_headers()
        
        async with httpx.AsyncClient() as client:
            response = await client.delete(
                f"{self.BASE_URL}{self.ENDPOINT}/queries/{query_id}",
                headers=headers
            )
            response.raise_for_status()
    
    async def get_sales_by_asin(
        self,
        asins: List[str],
        start_date: str,
        end_date: str,
        aggregate_by: str = "CHILD"
    ) -> Dict[str, Any]:
        """
        按 ASIN 查询销售和流量数据 (封装方法)
        
        Args:
            asins: ASIN 列表
            start_date: 开始日期 (YYYY-MM-DD)
            end_date: 结束日期 (YYYY-MM-DD)
            aggregate_by: 聚合方式 (CHILD, PARENT, SKU)
            
        Returns:
            查询结果
            
        Example:
            result = await api.get_sales_by_asin(
                asins=["B08597J4L9", "B0DTK2TFJ5"],
                start_date="2026-02-01",
                end_date="2026-03-01"
            )
        """
        # 构建 GraphQL 查询
        asins_str = ", ".join([f'"{asin}"' for asin in asins])
        
        query = f"""
        query {{
          analytics_salesAndTrafficByAsin(
            startDate: "{start_date}"
            endDate: "{end_date}"
            asins: [{asins_str}]
            aggregateBy: {aggregate_by}
          ) {{
            salesAndTrafficByAsin {{
              asin
              sales {{
                orderedProductSales {{
                  amount
                  currencyCode
                }}
                unitsOrdered
                unitsOrderedB2B
              }}
              traffic {{
                sessions
                pageViews
                buyBoxPercentage
              }}
            }}
          }}
        }}
        """
        
        # 提交查询
        create_response = await self.create_query(query)
        query_id = create_response.get("queryId")
        
        if not query_id:
            raise ValueError("Failed to create query: no queryId returned")
        
        return {
            "queryId": query_id,
            "status": "QUEUED",
            "message": "Query submitted successfully. Use get_query() to check status."
        }
    
    async def get_sales_by_date(
        self,
        start_date: str,
        end_date: str,
        marketplace_ids: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        按日期查询销售和流量数据 (封装方法)
        
        Args:
            start_date: 开始日期 (YYYY-MM-DD)
            end_date: 结束日期 (YYYY-MM-DD)
            marketplace_ids: 市场ID列表 (可选)
            
        Returns:
            查询结果
        """
        # 构建 GraphQL 查询
        query = f"""
        query {{
          analytics_salesAndTrafficByDate(
            startDate: "{start_date}"
            endDate: "{end_date}"
          ) {{
            salesAndTrafficByDate {{
              date
              sales {{
                orderedProductSales {{
                  amount
                  currencyCode
                }}
                unitsOrdered
              }}
              traffic {{
                sessions
                pageViews
              }}
            }}
          }}
        }}
        """
        
        # 提交查询
        create_response = await self.create_query(query)
        query_id = create_response.get("queryId")
        
        if not query_id:
            raise ValueError("Failed to create query: no queryId returned")
        
        return {
            "queryId": query_id,
            "status": "QUEUED",
            "message": "Query submitted successfully. Use get_query() to check status."
        }
    
    async def wait_for_query_completion(
        self,
        query_id: str,
        max_attempts: int = 30,
        sleep_seconds: int = 10
    ) -> Dict[str, Any]:
        """
        等待查询完成并获取结果
        
        Args:
            query_id: 查询ID
            max_attempts: 最大尝试次数
            sleep_seconds: 每次等待秒数
            
        Returns:
            查询结果
            
        Raises:
            TimeoutError: 超过最大尝试次数
        """
        import asyncio
        
        for attempt in range(max_attempts):
            query_info = await self.get_query(query_id)
            status = query_info.get("processingStatus")
            
            if status == "DONE":
                # 获取结果
                results = await self.get_query_results(query_id)
                return {
                    "status": "DONE",
                    "queryInfo": query_info,
                    "results": results
                }
            elif status == "FATAL":
                raise Exception(f"Query failed: {query_info.get('error', 'Unknown error')}")
            elif status == "CANCELLED":
                raise Exception("Query was cancelled")
            
            print(f"   ⏳ Query status: {status} (attempt {attempt + 1}/{max_attempts})")
            await asyncio.sleep(sleep_seconds)
        
        raise TimeoutError(f"Query did not complete within {max_attempts * sleep_seconds} seconds")


# 便捷函数
async def create_data_kiosk_query(graphql_query: str, marketplace: str = "ATVPDKIKX0DER") -> Dict[str, Any]:
    """便捷函数：创建 Data Kiosk 查询"""
    api = DataKioskAPI(marketplace=marketplace)
    return await api.create_query(graphql_query)


async def get_sales_data_by_asin(
    asins: List[str],
    start_date: str,
    end_date: str,
    marketplace: str = "ATVPDKIKX0DER"
) -> Dict[str, Any]:
    """
    便捷函数：获取 ASIN 销售数据 (完整流程)
    
    包含提交查询、等待完成、获取结果的完整流程
    """
    api = DataKioskAPI(marketplace=marketplace)
    
    # 提交查询
    submit_result = await api.get_sales_by_asin(asins, start_date, end_date)
    query_id = submit_result["queryId"]
    
    print(f"   📊 Query submitted: {query_id}")
    
    # 等待完成
    result = await api.wait_for_query_completion(query_id)
    
    return result
