# 玄机系统限制说明

## ❌ 为什么玄机无法直接配置主页

### Shopify API限制
1. **index.json 受保护**
   - Shopify不允许通过API直接修改主页模板
   - 只能通过官方主题编辑器操作
   - 安全考虑，防止恶意篡改

2. **themeFilesUpsert API限制**
   - 可以上传section文件（✅ 已完成）
   - 无法上传templates/index.json（❌ 受限）
   - 只能通过后台界面保存

3. **实时预览需求**
   - 主页配置需要实时预览效果
   - API无法实现所见即所得
   - 必须通过编辑器界面

---

## ✅ 玄机已完成的工作

| 任务 | 状态 |
|------|------|
| 上传桌游信息卡片section | ✅ 完成 |
| 上传组件清单section | ✅ 完成 |
| 发布Horizon主题 | ✅ 完成 |
| 下架非桌游产品 | ✅ 完成 |
| 恢复冰箱贴/手提袋 | ✅ 完成 |
| 配置主页布局 | ❌ 需手动 |

---

## 🎯 可行的解决方案

### 方案A：配置文件导入（推荐）
**时间：5分钟**

1. 下载 `homepage-config.json`
2. 进入Shopify后台 → 主题 → 编辑代码
3. 打开 `templates/index.json`
4. 替换内容为配置文件
5. 保存

### 方案B：分步配置清单
**时间：10分钟**

按照详细清单，在后台界面逐一添加：
1. 添加 Slideshow
2. 添加 Featured Collection
3. 添加 Rich Text
4. ...

### 方案C：屏幕共享指导
**时间：15分钟**

你共享屏幕，我语音指导每一步操作。

---

## 📋 配置文件预览

已生成配置文件：`themes/horizon-boardgame/homepage-config.json`

包含6个区块：
- Slideshow（轮播）
- Featured Collection（桌游）
- Collection List（分类）
- Rich Text（品牌故事）
- Featured Collection（周边）
- Newsletter（订阅）

---

## 💡 建议

选择 **方案A** 最快：
- 复制粘贴即可
- 无需学习操作
- 效果立即可见

需要我发送配置文件内容吗？
