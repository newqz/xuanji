"""
Shopify 文件资源管理器
管理图片、视频等资源文件

支持:
- 上传到 Shopify CDN
- 图片压缩和优化
- 资源列表管理
- 批量操作
"""
import base64
import json
from datetime import datetime
from typing import Any, Dict, List, Optional

import httpx

from config.settings import settings


class ShopifyAssetManager:
    """
    Shopify 资源管理器
    
    管理店铺的文件资源:
    - 图片上传
    - 视频上传
    - 文件列表查询
    - 批量操作
    """
    
    API_VERSION = "2024-10"
    
    def __init__(self):
        self.shop_url = settings.SHOPIFY_SHOP_URL
        self.access_token = settings.SHOPIFY_ACCESS_TOKEN
        self.endpoint = f"https://{self.shop_url}/admin/api/{self.API_VERSION}/graphql.json"
    
    def _get_headers(self) -> Dict[str, str]:
        """获取请求头"""
        return {
            "X-Shopify-Access-Token": self.access_token,
            "Content-Type": "application/json",
        }
    
    async def _execute(self, query: str, variables: Optional[Dict] = None) -> Dict[str, Any]:
        """执行GraphQL查询"""
        headers = self._get_headers()
        payload = {"query": query}
        if variables:
            payload["variables"] = variables
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                self.endpoint,
                headers=headers,
                json=payload,
                timeout=30.0
            )
            response.raise_for_status()
            result = response.json()
            
            if "errors" in result:
                raise Exception(f"GraphQL Error: {result['errors']}")
            
            return result.get("data", {})
    
    # ======================================
    # 文件列表查询
    # ======================================
    
    async def get_files(self, first: int = 50, query: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        获取店铺文件列表
        
        Args:
            first: 返回数量
            query: 搜索查询 (可选)
        
        Returns:
            文件列表
        """
        query_filter = f'query: "{query}"' if query else ""
        
        gql_query = f"""
        {{
          files(first: {first}, {query_filter}) {{
            edges {{
              node {{
                id
                alt
                createdAt
                updatedAt
                ... on MediaImage {{
                  image {{
                    url
                    width
                    height
                  }}
                }}
                ... on Video {{
                  sources {{
                    url
                    format
                  }}
                }}
              }}
            }}
          }}
        }}
        """
        
        result = await self._execute(gql_query)
        files_data = result.get("files", {}).get("edges", [])
        
        files = []
        for edge in files_data:
            node = edge.get("node", {})
            
            file_info = {
                "id": node.get("id", "").split("/")[-1],
                "gid": node.get("id"),
                "alt": node.get("alt"),
                "created_at": node.get("createdAt"),
                "updated_at": node.get("updatedAt"),
            }
            
            # 处理图片
            if "image" in node:
                image = node.get("image", {})
                file_info.update({
                    "type": "image",
                    "url": image.get("url"),
                    "width": image.get("width"),
                    "height": image.get("height"),
                })
            
            # 处理视频
            elif "sources" in node:
                sources = node.get("sources", [])
                file_info.update({
                    "type": "video",
                    "sources": sources,
                })
            
            files.append(file_info)
        
        return files
    
    # ======================================
    # 图片上传到主题
    # ======================================
    
    async def upload_image_to_theme(
        self,
        theme_id: str,
        filename: str,
        image_data: str,
        image_type: str = "URL"  # URL, BASE64
    ) -> Dict[str, Any]:
        """
        上传图片到主题资源目录
        
        Args:
            theme_id: 主题ID
            filename: 文件名 (如 "hero-banner.jpg")
            image_data: 图片数据 (URL 或 Base64)
            image_type: 数据类型 (URL 或 BASE64)
        
        Returns:
            上传结果
        """
        if not theme_id.startswith("gid://"):
            theme_id = f"gid://shopify/OnlineStoreTheme/{theme_id}"
        
        # 确保文件名在 assets 目录
        if not filename.startswith("assets/"):
            filename = f"assets/{filename}"
        
        mutation = """
        mutation themeFilesUpsert($themeId: ID!, $files: [OnlineStoreThemeFilesUpsertFileInput!]!) {
          themeFilesUpsert(themeId: $themeId, files: $files) {
            upsertedThemeFiles {
              filename
            }
            userErrors {
              field
              message
            }
          }
        }
        """
        
        file_input = {
            "filename": filename,
            "body": {
                "type": image_type,
                "value": image_data
            }
        }
        
        variables = {
            "themeId": theme_id,
            "files": [file_input]
        }
        
        result = await self._execute(mutation, variables)
        upsert_result = result.get("themeFilesUpsert", {})
        
        errors = upsert_result.get("userErrors", [])
        if errors:
            return {
                "success": False,
                "errors": errors
            }
        
        uploaded = upsert_result.get("upsertedThemeFiles", [])
        return {
            "success": True,
            "filename": filename,
            "url": f"https://{self.shop_url}/cdn/shop/{filename}",
            "message": f"图片已上传到 {filename}"
        }
    
    async def upload_image_from_url(
        self,
        theme_id: str,
        filename: str,
        image_url: str
    ) -> Dict[str, Any]:
        """
        从URL上传图片到主题
        
        Args:
            theme_id: 主题ID
            filename: 目标文件名
            image_url: 源图片URL
        
        Returns:
            上传结果
        """
        return await self.upload_image_to_theme(
            theme_id=theme_id,
            filename=filename,
            image_data=image_url,
            image_type="URL"
        )
    
    async def upload_image_from_base64(
        self,
        theme_id: str,
        filename: str,
        base64_data: str
    ) -> Dict[str, Any]:
        """
        从Base64上传图片到主题
        
        Args:
            theme_id: 主题ID
            filename: 目标文件名
            base64_data: Base64编码的图片数据
        
        Returns:
            上传结果
        """
        return await self.upload_image_to_theme(
            theme_id=theme_id,
            filename=filename,
            image_data=base64_data,
            image_type="BASE64"
        )
    
    # ======================================
    # 文件管理
    # ======================================
    
    async def delete_file(self, file_id: str) -> bool:
        """
        删除文件
        
        Args:
            file_id: 文件ID
        
        Returns:
            是否成功
        """
        if not file_id.startswith("gid://"):
            file_id = f"gid://shopify/GenericFile/{file_id}"
        
        mutation = """
        mutation fileDelete($id: ID!) {
          fileDelete(id: $id) {
            deletedFileId
            userErrors {
              field
              message
            }
          }
        }
        """
        
        variables = {"id": file_id}
        
        result = await self._execute(mutation, variables)
        delete_result = result.get("fileDelete", {})
        
        errors = delete_result.get("userErrors", [])
        if errors:
            raise Exception(f"删除失败: {errors}")
        
        return True
    
    async def update_file_alt(self, file_id: str, alt_text: str) -> Dict[str, Any]:
        """
        更新图片Alt文本 (SEO)
        
        Args:
            file_id: 文件ID
            alt_text: Alt文本
        
        Returns:
            更新结果
        """
        if not file_id.startswith("gid://"):
            file_id = f"gid://shopify/GenericFile/{file_id}"
        
        mutation = """
        mutation fileUpdate($input: FileUpdateInput!) {
          fileUpdate(input: $input) {
            file {
              id
              alt
            }
            userErrors {
              field
              message
            }
          }
        }
        """
        
        variables = {
            "input": {
                "id": file_id,
                "alt": alt_text
            }
        }
        
        result = await self._execute(mutation, variables)
        update_result = result.get("fileUpdate", {})
        
        errors = update_result.get("userErrors", [])
        if errors:
            return {
                "success": False,
                "errors": errors
            }
        
        return {
            "success": True,
            "file": update_result.get("file", {})
        }
    
    # ======================================
    # 统计和报告
    # ======================================
    
    async def get_asset_stats(self) -> Dict[str, Any]:
        """
        获取资源统计信息
        
        Returns:
            统计信息
        """
        files = await self.get_files(first=250)
        
        total = len(files)
        images = sum(1 for f in files if f.get("type") == "image")
        videos = sum(1 for f in files if f.get("type") == "video")
        
        # 按尺寸统计图片
        sizes = {"small": 0, "medium": 0, "large": 0}
        for f in files:
            if f.get("type") == "image":
                width = f.get("width", 0)
                if width < 500:
                    sizes["small"] += 1
                elif width < 1500:
                    sizes["medium"] += 1
                else:
                    sizes["large"] += 1
        
        return {
            "total_files": total,
            "images": images,
            "videos": videos,
            "image_sizes": sizes,
            "timestamp": datetime.utcnow().isoformat()
        }


# 全局实例
asset_manager = ShopifyAssetManager()
