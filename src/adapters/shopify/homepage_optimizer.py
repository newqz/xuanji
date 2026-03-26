"""
Shopify 主页优化器
分析主页配置并生成优化建议

支持:
- 主页结构分析
- AI内容生成 (模拟灵犀)
- 布局优化建议
- SEO优化建议
"""
import json
import random
from typing import Any, Dict, List, Optional

from adapters.shopify.theme_manager import theme_manager


class HomepageOptimizer:
    """
    主页优化器
    
    分析当前主页并提供优化方案
    """
    
    def __init__(self):
        self.optimization_rules = self._load_optimization_rules()
    
    def _load_optimization_rules(self) -> Dict:
        """加载优化规则"""
        return {
            "hero_section": {
                "required": True,
                "recommended_height": "70vh",
                "cta_count": {"min": 1, "max": 2},
            },
            "product_sections": {
                "min_count": 1,
                "max_products_per_section": 8,
            },
            "trust_signals": {
                "recommended": ["reviews", "testimonials", "guarantees"],
            },
            "seo": {
                "title_length": {"min": 30, "max": 60},
                "description_length": {"min": 120, "max": 160},
            }
        }
    
    async def analyze_homepage(self, theme_id: str) -> Dict[str, Any]:
        """
        分析当前主页配置
        
        Args:
            theme_id: 主题ID
        
        Returns:
            分析报告
        """
        # 获取当前主页配置
        content = await theme_manager.get_file_content(theme_id, "templates/index.json")
        
        if not content:
            return {
                "success": False,
                "message": "无法获取主页配置",
                "issues": ["主页模板不存在或为空"],
                "suggestions": []
            }
        
        try:
            template = json.loads(content)
        except json.JSONDecodeError:
            return {
                "success": False,
                "message": "主页模板格式无效",
                "issues": ["JSON解析失败"],
                "suggestions": ["检查模板文件格式"]
            }
        
        issues = []
        suggestions = []
        sections = template.get("sections", {})
        order = template.get("order", [])
        
        # 1. 检查 Hero Section
        has_hero = any(
            s.get("type") in ["image-banner", "slideshow", "video"]
            for s in sections.values()
        )
        if not has_hero:
            issues.append("缺少 Hero Banner 区块")
            suggestions.append({
                "type": "add_section",
                "section_type": "image-banner",
                "priority": "high",
                "reason": "首屏视觉吸引对转化率至关重要"
            })
        
        # 2. 检查产品展示
        product_sections = [
            s for s in sections.values()
            if s.get("type") in ["featured-collection", "product-grid", "collection-list"]
        ]
        if len(product_sections) == 0:
            issues.append("缺少产品展示区块")
            suggestions.append({
                "type": "add_section",
                "section_type": "featured-collection",
                "priority": "high",
                "reason": "需要展示热销产品"
            })
        elif len(product_sections) > 3:
            issues.append("产品展示区块过多")
            suggestions.append({
                "type": "optimize",
                "action": "reduce_product_sections",
                "priority": "medium",
                "reason": "产品区块过多会导致用户疲劳"
            })
        
        # 3. 检查社交证明
        trust_sections = [
            s for s in sections.values()
            if s.get("type") in ["testimonials", "reviews", "trust-badges"]
        ]
        if len(trust_sections) == 0:
            issues.append("缺少社交证明区块")
            suggestions.append({
                "type": "add_section",
                "section_type": "testimonials",
                "priority": "medium",
                "reason": "客户评价可提高转化率15-30%"
            })
        
        # 4. 检查CTA
        cta_count = sum(1 for s in sections.values() if "button" in str(s).lower())
        if cta_count < 2:
            issues.append("CTA按钮数量不足")
            suggestions.append({
                "type": "optimize",
                "action": "add_cta_buttons",
                "priority": "high",
                "reason": "清晰的行动号召可提高转化"
            })
        
        # 5. 分析区块顺序
        if order and len(order) > 0:
            first_section = sections.get(order[0], {})
            if first_section.get("type") not in ["image-banner", "slideshow", "video"]:
                suggestions.append({
                    "type": "reorder",
                    "action": "move_hero_to_top",
                    "priority": "high",
                    "reason": "Hero区块应该放在首屏"
                })
        
        # 6. 统计信息
        stats = {
            "total_sections": len(sections),
            "hero_sections": sum(1 for s in sections.values() if s.get("type") in ["image-banner", "slideshow"]),
            "product_sections": len(product_sections),
            "trust_sections": len(trust_sections),
            "cta_count": cta_count,
        }
        
        # 7. 评分
        score = self._calculate_score(issues, stats)
        
        return {
            "success": True,
            "message": "分析完成",
            "score": score,
            "stats": stats,
            "issues": issues,
            "suggestions": suggestions,
            "template": template
        }
    
    def _calculate_score(self, issues: List[str], stats: Dict) -> int:
        """计算主页评分 (0-100)"""
        score = 100
        
        # 扣分
        score -= len(issues) * 10
        
        # 加分
        if stats.get("hero_sections", 0) > 0:
            score += 10
        if stats.get("product_sections", 0) > 0:
            score += 10
        if stats.get("trust_sections", 0) > 0:
            score += 10
        if stats.get("cta_count", 0) >= 2:
            score += 10
        
        return max(0, min(100, score))
    
    async def generate_optimized_homepage(
        self,
        theme_id: str,
        optimization_goal: str = "conversion",  # conversion, branding, engagement
        style_preference: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        生成优化后的主页配置
        
        Args:
            theme_id: 主题ID
            optimization_goal: 优化目标 (conversion/branding/engagement)
            style_preference: 风格偏好 (minimal/modern/luxury/playful)
        
        Returns:
            优化后的主页配置
        """
        # 1. 分析当前主页
        analysis = await self.analyze_homepage(theme_id)
        
        if not analysis.get("success"):
            return analysis
        
        current_template = analysis.get("template", {})
        suggestions = analysis.get("suggestions", [])
        
        # 2. 获取店铺信息用于生成内容
        shop_info = await theme_manager.get_main_theme()
        shop_name = "NEWQZ"  # 默认名称
        
        # 3. 生成新的主页配置
        new_template = self._build_optimized_template(
            current_template,
            suggestions,
            optimization_goal,
            style_preference,
            shop_name
        )
        
        # 4. 生成变更说明
        changes = self._generate_changes_description(
            current_template,
            new_template
        )
        
        return {
            "success": True,
            "message": "生成优化方案成功",
            "data": {
                "current_score": analysis.get("score"),
                "optimized_template": new_template,
                "changes": changes,
                "preview_notes": [
                    "请在预览环境中查看效果",
                    "确认后再发布到线上",
                    "建议进行A/B测试对比"
                ]
            }
        }
    
    def _build_optimized_template(
        self,
        current: Dict,
        suggestions: List[Dict],
        goal: str,
        style: Optional[str],
        shop_name: str
    ) -> Dict:
        """构建优化后的模板"""
        
        # 基础模板结构
        new_template = {
            "sections": {},
            "order": []
        }
        
        section_counter = 1
        
        # 1. 添加 Hero Section (必须)
        hero_section_id = f"hero_{section_counter}"
        new_template["sections"][hero_section_id] = self._generate_hero_section(goal, style, shop_name)
        new_template["order"].append(hero_section_id)
        section_counter += 1
        
        # 2. 添加 Featured Collection
        collection_section_id = f"collection_{section_counter}"
        new_template["sections"][collection_section_id] = self._generate_collection_section(goal)
        new_template["order"].append(collection_section_id)
        section_counter += 1
        
        # 3. 添加 Brand Story (品牌目标)
        if goal == "branding":
            story_section_id = f"story_{section_counter}"
            new_template["sections"][story_section_id] = self._generate_story_section(shop_name)
            new_template["order"].append(story_section_id)
            section_counter += 1
        
        # 4. 添加 Testimonials
        testimonial_section_id = f"testimonials_{section_counter}"
        new_template["sections"][testimonial_section_id] = self._generate_testimonials_section()
        new_template["order"].append(testimonial_section_id)
        section_counter += 1
        
        # 5. 添加 Newsletter (互动目标)
        if goal == "engagement":
            newsletter_section_id = f"newsletter_{section_counter}"
            new_template["sections"][newsletter_section_id] = self._generate_newsletter_section()
            new_template["order"].append(newsletter_section_id)
            section_counter += 1
        
        # 6. 保留原模板中的一些自定义区块
        current_sections = current.get("sections", {})
        for section_id, section_config in current_sections.items():
            # 如果是不常见的自定义区块，保留它
            if section_config.get("type") not in [
                "image-banner", "slideshow", "featured-collection",
                "product-grid", "testimonials", "newsletter"
            ]:
                new_section_id = f"custom_{section_counter}"
                new_template["sections"][new_section_id] = section_config
                new_template["order"].append(new_section_id)
                section_counter += 1
        
        return new_template
    
    def _generate_hero_section(self, goal: str, style: Optional[str], shop_name: str) -> Dict:
        """生成 Hero Section 配置"""
        
        # 根据目标生成不同文案
        headlines = {
            "conversion": {
                "title": f"发现独特好物，{shop_name}为您精选",
                "subtitle": "限时优惠，新用户首单9折",
                "cta": "立即选购"
            },
            "branding": {
                "title": f"{shop_name} - 品质生活美学",
                "subtitle": "传承匠心，每一件都是艺术品",
                "cta": "探索品牌"
            },
            "engagement": {
                "title": "加入我们的创意社区",
                "subtitle": "2000+设计师的选择，分享您的灵感",
                "cta": "立即加入"
            }
        }
        
        content = headlines.get(goal, headlines["conversion"])
        
        return {
            "type": "image-banner",
            "settings": {
                "image": "",
                "image_overlay_opacity": 40,
                "image_height": "large",
                "desktop_content_position": "center",
                "desktop_content_alignment": "center",
                "show_text_box": True,
                "banner_heading": content["title"],
                "banner_text": content["subtitle"],
                "button_label": content["cta"],
                "button_link": "/collections/all",
                "button_style_secondary": False,
                "show_text_below": True
            }
        }
    
    def _generate_collection_section(self, goal: str) -> Dict:
        """生成产品集合区块"""
        return {
            "type": "featured-collection",
            "settings": {
                "title": "热销推荐" if goal == "conversion" else "精选系列",
                "collection": "",
                "products_to_show": 8 if goal == "conversion" else 4,
                "columns_desktop": 4,
                "show_view_all": True,
                "view_all_style": "solid",
                "enable_desktop_slider": False,
                "color_scheme": "background-1",
                "image_ratio": "adapt",
                "show_secondary_image": True,
                "show_vendor": False,
                "show_rating": True,
                "enable_quick_add": True,
                "columns_mobile": "2",
                "swipe_on_mobile": True,
                "padding_top": 36,
                "padding_bottom": 36
            }
        }
    
    def _generate_story_section(self, shop_name: str) -> Dict:
        """生成品牌故事区块"""
        return {
            "type": "rich-text",
            "settings": {
                "color_scheme": "background-2",
                "full_width": True,
                "padding_top": 40,
                "padding_bottom": 52
            },
            "blocks": {
                "heading": {
                    "type": "heading",
                    "settings": {
                        "heading": f"关于{shop_name}",
                        "heading_size": "h1"
                    }
                },
                "text": {
                    "type": "text",
                    "settings": {
                        "text": f"<p>{shop_name}致力于为您提供最优质的文创产品。我们相信，生活中的每一件物品都应该是有温度的艺术品。</p>"
                    }
                }
            },
            "block_order": ["heading", "text"]
        }
    
    def _generate_testimonials_section(self) -> Dict:
        """生成客户评价区块"""
        return {
            "type": "multicolumn",
            "settings": {
                "title": "客户好评",
                "heading_size": "h2",
                "image_width": "full",
                "image_ratio": "adapt",
                "columns_desktop": 3,
                "column_alignment": "center",
                "background_style": "primary",
                "button_label": "",
                "button_link": "",
                "color_scheme": "background-1",
                "columns_mobile": "1",
                "swipe_on_mobile": True,
                "padding_top": 36,
                "padding_bottom": 36
            },
            "blocks": {
                "column_1": {
                    "type": "column",
                    "settings": {
                        "title": "设计精美",
                        "text": "<p>收到产品很惊喜，包装和品质都很棒！</p>",
                        "link_label": "",
                        "link": ""
                    }
                },
                "column_2": {
                    "type": "column",
                    "settings": {
                        "title": "物流快速",
                        "text": "<p>下单第二天就收到了，非常满意！</p>",
                        "link_label": "",
                        "link": ""
                    }
                },
                "column_3": {
                    "type": "column",
                    "settings": {
                        "title": "客服专业",
                        "text": "<p>咨询了很多问题，客服都很耐心解答。</p>",
                        "link_label": "",
                        "link": ""
                    }
                }
            },
            "block_order": ["column_1", "column_2", "column_3"]
        }
    
    def _generate_newsletter_section(self) -> Dict:
        """生成邮件订阅区块"""
        return {
            "type": "newsletter",
            "settings": {
                "color_scheme": "accent-1",
                "full_width": True,
                "padding_top": 40,
                "padding_bottom": 52
            },
            "blocks": {
                "heading": {
                    "type": "heading",
                    "settings": {
                        "heading": "订阅获取优惠",
                        "heading_size": "h2"
                    }
                },
                "paragraph": {
                    "type": "paragraph",
                    "settings": {
                        "text": "<p>订阅我们的邮件，第一时间获取新品和优惠信息。</p>"
                    }
                }
            },
            "block_order": ["heading", "paragraph"]
        }
    
    def _generate_changes_description(self, old: Dict, new: Dict) -> List[str]:
        """生成变更说明"""
        changes = []
        
        old_sections = old.get("sections", {})
        new_sections = new.get("sections", {})
        
        # 计算变化
        added = len(new_sections) - len(old_sections)
        
        if added > 0:
            changes.append(f"新增 {added} 个区块")
        elif added < 0:
            changes.append(f"减少 {abs(added)} 个区块")
        else:
            changes.append("保持区块数量不变，优化内容")
        
        # 检查新添加的区块类型
        section_types = set()
        for section in new_sections.values():
            section_types.add(section.get("type"))
        
        if "image-banner" in section_types:
            changes.append("添加 Hero Banner 首屏展示")
        if "featured-collection" in section_types:
            changes.append("添加产品推荐区块")
        if "multicolumn" in section_types:
            changes.append("添加客户评价区块")
        if "newsletter" in section_types:
            changes.append("添加邮件订阅区块")
        
        return changes
    
    def generate_seo_recommendations(self, current_title: str = "", current_description: str = "") -> Dict[str, Any]:
        """
        生成SEO优化建议
        
        Args:
            current_title: 当前标题
            current_description: 当前描述
        
        Returns:
            SEO优化建议
        """
        recommendations = []
        
        # 标题优化
        if not current_title or len(current_title) < 30:
            recommendations.append({
                "field": "title",
                "current": current_title,
                "suggested": "NEWQZ - 发现独特文创设计 | 品质生活美学",
                "reason": "标题太短，应包含品牌名和关键词"
            })
        
        # 描述优化
        if not current_description or len(current_description) < 120:
            recommendations.append({
                "field": "description",
                "current": current_description,
                "suggested": "NEWQZ为您精选全球优质文创产品。发现独特设计，提升生活美学。新用户首单9折优惠，立即探索！",
                "reason": "描述应包含关键词和促销信息"
            })
        
        return {
            "success": True,
            "recommendations": recommendations,
            "checklist": [
                "✅ 标题包含品牌名",
                "✅ 标题包含核心关键词",
                "✅ 描述长度 120-160 字符",
                "✅ 描述包含行动号召",
                "📋 添加结构化数据",
                "📋 优化图片alt标签"
            ]
        }


# 全局实例
homepage_optimizer = HomepageOptimizer()
