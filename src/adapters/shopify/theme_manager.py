"""
Shopify 主题管理器
管理主题文件、模板和资源

支持 Online Store 2.0 JSON 模板架构
文档: https://shopify.dev/docs/api/admin-graphql/latest/objects/OnlineStoreTheme
"""
import base64
import json
from datetime import datetime
from typing import Any, Dict, List, Optional, Union

import httpx

from config.settings import settings


class ShopifyThemeManager:
    """
    Shopify 主题管理器
    
    核心功能:
    - 获取主题列表和详情
    - 读取/更新主题文件
    - 创建主题备份
    - 管理模板文件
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
    # 主题列表和详情
    # ======================================
    
    async def get_themes(self) -> List[Dict[str, Any]]:
        """
        获取所有主题列表
        
        Returns:
            主题列表，包含id、name、role(MAIN/UNPUBLISHED)等信息
        """
        query = """
        {
          themes(first: 20) {
            edges {
              node {
                id
                name
                role
                createdAt
                updatedAt
                processing
              }
            }
          }
        }
        """
        
        result = await self._execute(query)
        themes_data = result.get("themes", {}).get("edges", [])
        
        themes = []
        for edge in themes_data:
            node = edge.get("node", {})
            themes.append({
                "id": node.get("id", "").split("/")[-1],
                "gid": node.get("id"),
                "name": node.get("name"),
                "role": node.get("role"),  # MAIN(已发布) / UNPUBLISHED(未发布)
                "created_at": node.get("createdAt"),
                "updated_at": node.get("updatedAt"),
                "processing": node.get("processing"),
            })
        
        return themes
    
    async def get_theme(self, theme_id: str) -> Optional[Dict[str, Any]]:
        """
        获取单个主题详情
        
        Args:
            theme_id: 主题ID (可以是gid或纯数字)
        
        Returns:
            主题详情
        """
        # 确保是完整GID格式
        if not theme_id.startswith("gid://"):
            theme_id = f"gid://shopify/OnlineStoreTheme/{theme_id}"
        
        query = f"""
        {{
          theme(id: "{theme_id}") {{
            id
            name
            role
            createdAt
            updatedAt
            processing
          }}
        }}
        """
        
        result = await self._execute(query)
        theme = result.get("theme")
        
        if not theme:
            return None
        
        return {
            "id": theme.get("id", "").split("/")[-1],
            "gid": theme.get("id"),
            "name": theme.get("name"),
            "role": theme.get("role"),
            "created_at": theme.get("createdAt"),
            "updated_at": theme.get("updatedAt"),
            "processing": theme.get("processing"),
        }
    
    async def get_main_theme(self) -> Optional[Dict[str, Any]]:
        """获取当前发布的主题"""
        themes = await self.get_themes()
        for theme in themes:
            if theme.get("role") == "MAIN":
                return theme
        return themes[0] if themes else None
    
    # ======================================
    # 主题文件管理
    # ======================================
    
    async def get_theme_files(self, theme_id: str, filenames: Optional[List[str]] = None) -> List[Dict[str, Any]]:
        """
        获取主题文件列表
        
        Args:
            theme_id: 主题ID
            filenames: 指定文件名列表(可选)，如 ["templates/index.json", "assets/theme.css"]
        
        Returns:
            文件列表，包含文件名和内容
        """
        if not theme_id.startswith("gid://"):
            theme_id = f"gid://shopify/OnlineStoreTheme/{theme_id}"
        
        # 构建查询
        if filenames:
            files_arg = f'filenames: {json.dumps(filenames)}'
        else:
            files_arg = "first: 100"
        
        query = f"""
        {{
          theme(id: "{theme_id}") {{
            files({files_arg}) {{
              nodes {{
                filename
                contentType
                createdAt
                updatedAt
                body {{
                  ... on OnlineStoreThemeFileBodyText {{
                    content
                  }}
                  ... on OnlineStoreThemeFileBodyBase64 {{
                    contentBase64
                  }}
                  ... on OnlineStoreThemeFileBodyUrl {{
                    url
                  }}
                }}
              }}
            }}
          }}
        }}
        """
        
        result = await self._execute(query)
        theme = result.get("theme", {})
        files_data = theme.get("files", {}).get("nodes", [])
        
        files = []
        for file_data in files_data:
            body = file_data.get("body", {})
            
            # 根据类型获取内容
            content = None
            if "content" in body:
                content = body["content"]
            elif "contentBase64" in body:
                content = base64.b64decode(body["contentBase64"]).decode('utf-8')
            elif "url" in body:
                content = body["url"]
            
            files.append({
                "filename": file_data.get("filename"),
                "content_type": file_data.get("contentType"),
                "created_at": file_data.get("createdAt"),
                "updated_at": file_data.get("updatedAt"),
                "content": content,
            })
        
        return files
    
    async def get_file_content(self, theme_id: str, filename: str) -> Optional[str]:
        """
        获取单个文件内容
        
        Args:
            theme_id: 主题ID
            filename: 文件名，如 "templates/index.json"
        
        Returns:
            文件内容
        """
        files = await self.get_theme_files(theme_id, [filename])
        if files:
            return files[0].get("content")
        return None
    
    async def update_files(self, theme_id: str, files: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        批量更新主题文件
        
        Args:
            theme_id: 主题ID
            files: 文件列表，每个文件包含:
                - filename: 文件名
                - content: 文件内容
                - type: 内容类型 (TEXT, BASE64, URL)
        
        Returns:
            更新结果
        """
        if not theme_id.startswith("gid://"):
            theme_id = f"gid://shopify/OnlineStoreTheme/{theme_id}"
        
        # 构建文件输入
        files_input = []
        for file in files:
            file_input = {
                "filename": file["filename"],
                "body": {
                    "type": file.get("type", "TEXT"),
                }
            }
            
            if file_input["body"]["type"] == "TEXT":
                file_input["body"]["value"] = file["content"]
            elif file_input["body"]["type"] == "BASE64":
                file_input["body"]["value"] = base64.b64encode(file["content"].encode()).decode()
            elif file_input["body"]["type"] == "URL":
                file_input["body"]["value"] = file["content"]
            
            files_input.append(file_input)
        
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
        
        variables = {
            "themeId": theme_id,
            "files": files_input
        }
        
        result = await self._execute(mutation, variables)
        upsert_result = result.get("themeFilesUpsert", {})
        
        errors = upsert_result.get("userErrors", [])
        if errors:
            return {
                "success": False,
                "errors": errors,
                "updated_files": []
            }
        
        updated = upsert_result.get("upsertedThemeFiles", [])
        return {
            "success": True,
            "updated_files": [f["filename"] for f in updated],
            "count": len(updated)
        }
    
    async def delete_files(self, theme_id: str, filenames: List[str]) -> Dict[str, Any]:
        """
        删除主题文件
        
        Args:
            theme_id: 主题ID
            filenames: 要删除的文件名列表
        
        Returns:
            删除结果
        """
        if not theme_id.startswith("gid://"):
            theme_id = f"gid://shopify/OnlineStoreTheme/{theme_id}"
        
        mutation = """
        mutation themeFilesDelete($themeId: ID!, $files: [String!]!) {
          themeFilesDelete(themeId: $themeId, files: $files) {
            deletedThemeFiles {
              filename
            }
            userErrors {
              field
              message
            }
          }
        }
        """
        
        variables = {
            "themeId": theme_id,
            "files": filenames
        }
        
        result = await self._execute(mutation, variables)
        delete_result = result.get("themeFilesDelete", {})
        
        errors = delete_result.get("userErrors", [])
        if errors:
            return {
                "success": False,
                "errors": errors
            }
        
        deleted = delete_result.get("deletedThemeFiles", [])
        return {
            "success": True,
            "deleted_files": [f["filename"] for f in deleted],
            "count": len(deleted)
        }
    
    # ======================================
    # 主题操作
    # ======================================
    
    async def duplicate_theme(self, theme_id: str, new_name: str) -> Optional[Dict[str, Any]]:
        """
        复制主题 (创建备份)
        
        注意: Shopify API 不直接支持主题复制。
        此方法通过下载所有文件然后创建新主题来实现备份。
        
        Args:
            theme_id: 源主题ID
            new_name: 新主题名称
        
        Returns:
            新主题信息
        
        Raises:
            Exception: 当前API版本不支持主题复制
        """
        # 由于 Shopify GraphQL API 不直接支持主题复制，
        # 我们返回一个友好的错误信息
        raise Exception(
            "主题复制功能需要 Shopify Plus 或使用 REST Asset API。\n"
            "建议操作: 在 Shopify 后台手动复制主题，或联系管理员。"
        )
    
    async def publish_theme(self, theme_id: str) -> bool:
        """
        发布主题 (设置为当前主题)
        
        Args:
            theme_id: 主题ID
        
        Returns:
            是否成功
        """
        if not theme_id.startswith("gid://"):
            theme_id = f"gid://shopify/OnlineStoreTheme/{theme_id}"
        
        mutation = """
        mutation themePublish($themeId: ID!) {
          themePublish(themeId: $themeId) {
            theme {
              id
              role
            }
            userErrors {
              field
              message
            }
          }
        }
        """
        
        variables = {"themeId": theme_id}
        
        result = await self._execute(mutation, variables)
        publish_result = result.get("themePublish", {})
        
        errors = publish_result.get("userErrors", [])
        if errors:
            raise Exception(f"发布主题失败: {errors}")
        
        return True


# 全局实例
theme_manager = ShopifyThemeManager()
