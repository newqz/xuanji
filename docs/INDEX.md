# 玄机系统文档索引
## 版本: v0.3.1
## 最后更新: 2026-03-03

---

## 📚 按角色导航

### 👨‍💻 开发者
| 文档 | 说明 | 优先级 |
|------|------|--------|
| [开发者协作指南](DEVELOPER_GUIDE.md) | 开发规范、代码结构、调试技巧 | ⭐⭐⭐ |
| [API使用示例](API_EXAMPLES.md) | 完整代码示例，即拿即用 | ⭐⭐⭐ |
| [API参考](API_REFERENCE.md) | RESTful API文档 | ⭐⭐ |
| [故障排查](TROUBLESHOOTING.md) | 常见问题及解决方案 | ⭐⭐ |

### 🔧 DevOps/运维
| 文档 | 说明 | 优先级 |
|------|------|--------|
| [部署指南](DEPLOY_PRODUCTION.md) | 生产环境部署 | ⭐⭐⭐ |
| [故障排查](TROUBLESHOOTING.md) | 问题诊断和解决 | ⭐⭐⭐ |
| [.env配置模板](../.env.example) | 环境变量配置 | ⭐⭐ |

### 👤 产品经理/业务
| 文档 | 说明 | 优先级 |
|------|------|--------|
| [使用说明书](../USER_MANUAL.md) | 完整功能说明 | ⭐⭐⭐ |
| [架构设计](../ARCHITECTURE.md) | 系统架构详解 | ⭐⭐ |
| [Phase 2报告](../PHASE2_REPORT.md) | 开发进度报告 | ⭐⭐ |

### 🆕 新手入门
| 文档 | 说明 | 优先级 |
|------|------|--------|
| [快速开始](../QUICKSTART.md) | 5分钟启动服务 | ⭐⭐⭐ |
| [自授权配置](SELF_AUTHORIZATION.md) | Amazon SP-API配置 | ⭐⭐⭐ |
| [API使用示例](API_EXAMPLES.md) | 从简单到复杂 | ⭐⭐ |

---

## 📖 按主题导航

### Amazon SP-API
| 文档 | 说明 |
|------|------|
| [自授权配置](SELF_AUTHORIZATION.md) | 详细的自授权步骤 |
| [API使用示例](API_EXAMPLES.md) | Orders/Inventory/Reports等示例 |
| [故障排查](TROUBLESHOOTING.md) | 401/403/429等错误处理 |

### 开发相关
| 文档 | 说明 |
|------|------|
| [开发者协作指南](DEVELOPER_GUIDE.md) | 代码规范、开发流程 |
| [API使用示例](API_EXAMPLES.md) | 完整代码示例 |
| [故障排查](TROUBLESHOOTING.md) | 调试技巧 |

### 配置和部署
| 文档 | 说明 |
|------|------|
| [.env.example](../.env.example) | 环境变量模板 |
| [部署指南](DEPLOY_PRODUCTION.md) | 生产部署 |
| [自授权配置](SELF_AUTHORIZATION.md) | Amazon配置 |

---

## 🗂️ 文档结构

```
xuanji/docs/
├── INDEX.md                    # 本文档 (入口)
├── DEVELOPER_GUIDE.md          # 开发者协作指南
├── API_EXAMPLES.md             # API使用示例集
├── TROUBLESHOOTING.md          # 故障排查指南
├── SELF_AUTHORIZATION.md       # Amazon自授权配置
├── SP_API_IMPROVEMENTS.md      # 改进任务清单
└── README.md -> ../README_v2.md # 主README链接

根目录文档:
├── README_v2.md               # 系统概览
├── USER_MANUAL.md             # 使用说明书
├── API_REFERENCE.md           # API参考
├── ARCHITECTURE.md            # 架构设计
├── QUICKSTART.md              # 快速开始
├── CHANGELOG_v0.3.1.md        # 更新日志
└── .env.example               # 配置模板
```

---

## 🔍 快速查找

### 按问题类型

**配置问题**
- [环境变量配置](../.env.example)
- [自授权配置](SELF_AUTHORIZATION.md)

**开发问题**
- [开发者协作指南](DEVELOPER_GUIDE.md)
- [API使用示例](API_EXAMPLES.md)

**错误处理**
- [故障排查指南](TROUBLESHOOTING.md)
- [API使用示例 - 错误处理部分](API_EXAMPLES.md#错误处理)

**限流管理**
- [API使用示例 - 限流管理](API_EXAMPLES.md#限流管理)
- [故障排查 - 限流警告](TROUBLESHOOTING.md#1-限流警告-429-too-many-requests)

---

## 📝 文档更新记录

| 日期 | 更新内容 | 版本 |
|------|----------|------|
| 2026-03-03 | 新增 SP-API 改进文档 | v0.3.1 |
| 2026-03-03 | 新增开发者协作指南 | v0.3.1 |
| 2026-03-03 | 新增API使用示例 | v0.3.1 |
| 2026-03-03 | 新增故障排查指南 | v0.3.1 |
| 2026-03-03 | 新增自授权配置指南 | v0.3.1 |
| 2026-03-03 | 新增.env配置模板 | v0.3.1 |
| 2026-03-03 | 创建本文档索引 | v0.3.1 |

---

## 💡 使用建议

1. **新手**: 从 [快速开始](../QUICKSTART.md) → [自授权配置](SELF_AUTHORIZATION.md) → [API使用示例](API_EXAMPLES.md)

2. **开发者**: 阅读 [开发者协作指南](DEVELOPER_GUIDE.md) → 查看 [API使用示例](API_EXAMPLES.md) → 参考 [故障排查](TROUBLESHOOTING.md)

3. **故障处理**: 先查 [故障排查指南](TROUBLESHOOTING.md) → 再查 [自授权配置](SELF_AUTHORIZATION.md) 的常见问题

4. **配置部署**: 复制 [.env.example](../.env.example) → 按照 [自授权配置](SELF_AUTHORIZATION.md) 获取凭证

---

*最后更新: 2026-03-03*
*维护者: 千影 (Qianying)*
