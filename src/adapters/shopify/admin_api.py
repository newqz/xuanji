"""
Shopify Admin API 适配器
https://shopify.dev/api/admin-rest
"""
from datetime import datetime
from typing import Any, Dict, List, Optional

import httpx

from config.settings import settings
from models.schemas import Inventory, Order, OrderItem, OrderStatus, PlatformType


class ShopifyAPI:
    """Shopify Admin API 客户端"""
    
    API_VERSION = "2024-01"  # API版本
    
    def __init__(self):
        self.shop_url = settings.SHOPIFY_SHOP_URL
        self.access_token = settings.SHOPIFY_ACCESS_TOKEN
        self.base_url = f"https://{self.shop_url}/admin/api/{self.API_VERSION}"
    
    def _get_headers(self) -> Dict[str, str]:
        """获取请求头"""
        return {
            "X-Shopify-Access-Token": self.access_token,
            "Content-Type": "application/json",
        }
    
    async def get_orders(
        self,
        status: Optional[str] = None,
        created_at_min: Optional[datetime] = None,
        limit: int = 50,
    ) -> List[Order]:
        """
        获取订单列表
        https://shopify.dev/docs/api/admin-rest/2024-01/resources/order#get-orders
        """
        params = {
            "limit": min(limit, 250),  # Shopify最大250
        }
        
        if status:
            params["status"] = status
        
        if created_at_min:
            params["created_at_min"] = created_at_min.isoformat()
        
        headers = self._get_headers()
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/orders.json",
                headers=headers,
                params=params,
            )
            response.raise_for_status()
            data = response.json()
            
            orders = []
            for order_data in data.get("orders", []):
                orders.append(self._transform_order(order_data))
            
            return orders
    
    async def get_order(self, order_id: int) -> Optional[Order]:
        """获取单个订单详情"""
        headers = self._get_headers()
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/orders/{order_id}.json",
                headers=headers,
            )
            response.raise_for_status()
            data = response.json()
            
            return self._transform_order(data.get("order", {}))
    
    async def get_products(self, limit: int = 50) -> List[Dict[str, Any]]:
        """
        获取产品列表
        https://shopify.dev/docs/api/admin-rest/2024-01/resources/product#get-products
        """
        headers = self._get_headers()
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/products.json",
                headers=headers,
                params={"limit": min(limit, 250)},
            )
            response.raise_for_status()
            data = response.json()
            
            return data.get("products", [])
    
    async def get_inventory_levels(self, inventory_item_ids: Optional[List[int]] = None, location_id: Optional[int] = None) -> List[Inventory]:
        """
        获取库存信息
        https://shopify.dev/docs/api/admin-rest/2024-01/resources/inventorylevel#get-inventory-levels
        """
        headers = self._get_headers()
        
        # 如果没有指定参数，先获取locations
        if not inventory_item_ids and not location_id:
            # 尝试获取所有库存（通过先获取locations）
            try:
                locations = await self.get_locations()
                if locations:
                    location_id = locations[0].get('id')
            except Exception:
                # 如果获取失败，返回空列表
                return []
        
        params = {}
        if inventory_item_ids:
            params["inventory_item_ids"] = ",".join(map(str, inventory_item_ids))
        if location_id:
            params["location_ids"] = str(location_id)
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/inventory_levels.json",
                headers=headers,
                params=params,
            )
            
            # 422错误通常表示缺少必要参数
            if response.status_code == 422:
                # 尝试获取所有库存（不带参数可能不被允许）
                return []
            
            response.raise_for_status()
            data = response.json()
            
            inventory_list = []
            for inv_data in data.get("inventory_levels", []):
                inventory_list.append(self._transform_inventory(inv_data))
            
            return inventory_list
    
    async def get_locations(self) -> List[Dict[str, Any]]:
        """获取仓库/门店列表"""
        headers = self._get_headers()
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/locations.json",
                headers=headers,
            )
            response.raise_for_status()
            data = response.json()
            
            return data.get("locations", [])
    
    async def get_shop_info(self) -> Dict[str, Any]:
        """获取店铺信息"""
        headers = self._get_headers()
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/shop.json",
                headers=headers,
            )
            response.raise_for_status()
            data = response.json()
            
            return data.get("shop", {})
    
    def _transform_order(self, data: Dict[str, Any]) -> Order:
        """转换Shopify订单数据为标准模型"""
        # 状态映射
        status_map = {
            "open": OrderStatus.PENDING,
            "closed": OrderStatus.DELIVERED,
            "cancelled": OrderStatus.CANCELLED,
        }
        
        # 转换商品项
        items = []
        for item_data in data.get("line_items", []):
            items.append(self._transform_order_item(item_data))
        
        # 解析地址
        shipping_address = data.get("shipping_address", {})
        
        return Order(
            order_id=str(data.get("id", "")),
            platform=PlatformType.SHOPIFY,
            store_id=self.shop_url.replace(".myshopify.com", ""),
            status=status_map.get(data.get("closed_at") and "closed" or "open", OrderStatus.PENDING),
            order_date=datetime.fromisoformat(data.get("created_at", "").replace("Z", "+00:00")),
            buyer_name=f"{data.get('customer', {}).get('first_name', '')} {data.get('customer', {}).get('last_name', '')}".strip(),
            buyer_email=data.get("customer", {}).get("email"),
            items=items,
            subtotal=float(data.get("subtotal_price", 0)),
            shipping=float(data.get("total_shipping_price_set", {}).get("shop_money", {}).get("amount", 0)),
            tax=float(data.get("total_tax", 0)),
            total=float(data.get("total_price", 0)),
            currency=data.get("currency", "USD"),
            shipping_address={
                "name": shipping_address.get("name"),
                "address1": shipping_address.get("address1"),
                "city": shipping_address.get("city"),
                "province": shipping_address.get("province"),
                "country": shipping_address.get("country"),
                "zip": shipping_address.get("zip"),
            } if shipping_address else None,
        )
    
    def _transform_order_item(self, data: Dict[str, Any]) -> OrderItem:
        """转换Shopify订单商品数据"""
        return OrderItem(
            sku=data.get("sku", ""),
            asin=None,  # Shopify没有ASIN
            product_name=data.get("name", ""),
            quantity=int(data.get("quantity", 1)),
            unit_price=float(data.get("price", 0)),
            total_price=float(data.get("price", 0)) * int(data.get("quantity", 1)),
        )
    
    def _transform_inventory(self, data: Dict[str, Any]) -> Inventory:
        """转换Shopify库存数据"""
        return Inventory(
            sku=str(data.get("inventory_item_id", "")),
            asin=None,
            platform=PlatformType.SHOPIFY,
            store_id=self.shop_url.replace(".myshopify.com", ""),
            quantity_available=int(data.get("available", 0)),
            quantity_inbound=0,  # Shopify不区分
            quantity_reserved=0,
            warehouse_id=str(data.get("location_id", "")),
            updated_at=datetime.fromisoformat(data.get("updated_at", "").replace("Z", "+00:00")) if data.get("updated_at") else datetime.utcnow(),
        )
    
    # ======================================
    # 商品编辑功能
    # ======================================
    
    async def create_product(self, product_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        创建新商品
        https://shopify.dev/docs/api/admin-rest/2024-01/resources/product#post-products
        """
        headers = self._get_headers()
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/products.json",
                headers=headers,
                json={"product": product_data},
            )
            response.raise_for_status()
            return response.json().get("product", {})
    
    async def update_product(self, product_id: int, product_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        更新商品信息
        https://shopify.dev/docs/api/admin-rest/2024-01/resources/product#put-products-product-id
        """
        headers = self._get_headers()
        
        async with httpx.AsyncClient() as client:
            response = await client.put(
                f"{self.base_url}/products/{product_id}.json",
                headers=headers,
                json={"product": product_data},
            )
            response.raise_for_status()
            return response.json().get("product", {})
    
    async def delete_product(self, product_id: int) -> bool:
        """
        删除商品
        https://shopify.dev/docs/api/admin-rest/2024-01/resources/product#delete-products-product-id
        """
        headers = self._get_headers()
        
        async with httpx.AsyncClient() as client:
            response = await client.delete(
                f"{self.base_url}/products/{product_id}.json",
                headers=headers,
            )
            return response.status_code == 200
    
    async def get_product(self, product_id: int) -> Optional[Dict[str, Any]]:
        """获取单个商品详情"""
        headers = self._get_headers()
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/products/{product_id}.json",
                headers=headers,
            )
            if response.status_code == 404:
                return None
            response.raise_for_status()
            return response.json().get("product", {})
    
    async def update_inventory(self, inventory_item_id: int, location_id: int, available: int) -> Dict[str, Any]:
        """
        更新商品库存
        https://shopify.dev/docs/api/admin-rest/2024-01/resources/inventorylevel#post-inventory-levels-set
        """
        headers = self._get_headers()
        
        data = {
            "location_id": location_id,
            "inventory_item_id": inventory_item_id,
            "available": available,
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/inventory_levels/set.json",
                headers=headers,
                json=data,
            )
            response.raise_for_status()
            return response.json().get("inventory_level", {})
    
    async def create_page(self, page_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        创建自定义页面（如About Us, Contact等）
        https://shopify.dev/docs/api/admin-rest/2024-01/resources/page#post-pages
        """
        headers = self._get_headers()
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/pages.json",
                headers=headers,
                json={"page": page_data},
            )
            response.raise_for_status()
            return response.json().get("page", {})
    
    async def update_page(self, page_id: int, page_data: Dict[str, Any]) -> Dict[str, Any]:
        """更新自定义页面"""
        headers = self._get_headers()
        
        async with httpx.AsyncClient() as client:
            response = await client.put(
                f"{self.base_url}/pages/{page_id}.json",
                headers=headers,
                json={"page": page_data},
            )
            response.raise_for_status()
            return response.json().get("page", {})


# 全局Shopify客户端实例
shopify_client = ShopifyAPI()
