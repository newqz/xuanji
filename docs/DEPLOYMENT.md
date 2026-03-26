# 玄机系统 部署指南

**版本**: v0.2.0  
**日期**: 2026-02-28  
**环境**: Linux / Docker

---

## 📋 目录

1. [环境要求](#环境要求)
2. [本地开发部署](#本地开发部署)
3. [生产环境部署](#生产环境部署)
4. [Docker部署](#docker部署)
5. [配置说明](#配置说明)
6. [监控与日志](#监控与日志)
7. [备份与恢复](#备份与恢复)

---

## 环境要求

### 基础环境

| 组件 | 版本要求 | 说明 |
|-----|---------|------|
| Python | 3.11+ | 推荐使用Python 3.11 |
| pip | 22.0+ | Python包管理 |
| Docker | 20.0+ | 可选，用于容器化部署 |
| Docker Compose | 2.0+ | 可选，用于多服务编排 |

### 系统要求

- **CPU**: 2核+
- **内存**: 4GB+
- **磁盘**: 10GB+
- **网络**: 可访问外网（调用Shopify/Amazon API）

---

## 本地开发部署

### 1. 克隆项目

```bash
cd /root/.openclaw/workspace
git clone [项目地址] xuanji  # 如有Git仓库
cd xuanji
```

### 2. 创建虚拟环境

```bash
python3.11 -m venv venv
source venv/bin/activate
```

### 3. 安装依赖

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. 配置环境变量

```bash
cp config/.env.example config/.env
nano config/.env  # 编辑配置文件
```

**必填配置**:
```bash
# Shopify
SHOPIFY_SHOP_URL=newqz-store.myshopify.com
SHOPIFY_ACCESS_TOKEN=your-access-token

# Amazon (可选)
AMAZON_CLIENT_ID=your-client-id
AMAZON_CLIENT_SECRET=your-client-secret
AMAZON_REFRESH_TOKEN=your-refresh-token
```

### 5. 启动服务

#### 方式一：直接启动

```bash
python -m uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload
```

#### 方式二：使用脚本

```bash
./start.sh dev
```

### 6. 验证部署

```bash
# 健康检查
curl http://localhost:8000/health

# 查看API文档
open http://localhost:8000/docs
```

---

## 生产环境部署

### 1. 环境准备

```bash
# 创建应用目录
sudo mkdir -p /opt/xuanji
sudo chown $USER:$USER /opt/xuanji

# 复制项目文件
cp -r /root/.openclaw/workspace/xuanji/* /opt/xuanji/
```

### 2. 配置生产环境

```bash
cd /opt/xuanji

# 编辑生产配置
nano config/.env
```

**生产环境配置**:
```bash
# 基础配置
ENVIRONMENT=production
DEBUG=false
SECRET_KEY=your-strong-secret-key-here

# 数据库（生产环境推荐PostgreSQL）
DATABASE_URL=postgresql+asyncpg://user:pass@localhost:5432/xuanji

# Redis缓存
REDIS_URL=redis://localhost:6379/0

# 日志级别
LOG_LEVEL=WARNING
```

### 3. 使用Systemd管理

创建服务文件 `/etc/systemd/system/xuanji.service`:

```ini
[Unit]
Description=玄机系统 - 电商数据中枢
After=network.target

[Service]
Type=simple
User=xuanji
Group=xuanji
WorkingDirectory=/opt/xuanji
Environment=PATH=/opt/xuanji/venv/bin
EnvironmentFile=/opt/xuanji/config/.env
ExecStart=/opt/xuanji/venv/bin/uvicorn api.main:app --host 0.0.0.0 --port 8000
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

启用并启动服务:

```bash
sudo systemctl daemon-reload
sudo systemctl enable xuanji
sudo systemctl start xuanji

# 查看状态
sudo systemctl status xuanji
```

### 4. Nginx反向代理

创建配置 `/etc/nginx/sites-available/xuanji`:

```nginx
server {
    listen 80;
    server_name xuanji.yourdomain.com;

    location / {
        proxy_pass http://localhost:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_cache_bypass $http_upgrade;
    }
}
```

启用配置:

```bash
sudo ln -s /etc/nginx/sites-available/xuanji /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

---

## Docker部署

### 1. 快速启动

```bash
cd /root/.openclaw/workspace/xuanji

# 开发环境
docker-compose -f docker-compose.dev.yml up -d

# 生产环境
docker-compose up -d
```

### 2. 查看日志

```bash
# 实时日志
docker-compose logs -f xuanji-api

# 最近100行
docker-compose logs --tail=100 xuanji-api
```

### 3. 重启服务

```bash
docker-compose restart xuanji-api
```

### 4. 更新代码

```bash
# 拉取最新代码
git pull

# 重建并重启
docker-compose up -d --build
```

---

## 配置说明

### 完整配置项

```bash
# ======================================
# 基础配置
# ======================================
APP_NAME=玄机
APP_VERSION=0.2.0
DEBUG=false                    # 生产环境设为false
ENVIRONMENT=production         # development/production
HOST=0.0.0.0
PORT=8000

# ======================================
# 安全
# ======================================
SECRET_KEY=your-secret-key     # 生产环境必须修改
ACCESS_TOKEN_EXPIRE_MINUTES=60

# ======================================
# 数据库
# ======================================
# SQLite（开发）
DATABASE_URL=sqlite:///./xuanji.db

# PostgreSQL（生产）
# DATABASE_URL=postgresql+asyncpg://user:pass@localhost:5432/xuanji

# ======================================
# Redis缓存
# ======================================
REDIS_URL=redis://localhost:6379/0
REDIS_PASSWORD=                  # 如有密码

# ======================================
# Shopify API
# ======================================
SHOPIFY_SHOP_URL=newqz-store.myshopify.com
SHOPIFY_ACCESS_TOKEN=shpat_xxx

# ======================================
# Amazon SP-API
# ======================================
AMAZON_CLIENT_ID=amzn1.application...
AMAZON_CLIENT_SECRET=amzn1.oa2-cs...
AMAZON_REFRESH_TOKEN=Atzr|...
AWS_REGION=us-east-1

# ======================================
# 日志
# ======================================
LOG_LEVEL=INFO                  # DEBUG/INFO/WARNING/ERROR
LOG_FORMAT=json                 # json/text

# ======================================
# 监控
# ======================================
ENABLE_METRICS=true
METRICS_PORT=9090
```

---

## 监控与日志

### 日志位置

```
# 应用日志
/var/log/xuanji/app.log
/var/log/xuanji/error.log

# 或者Docker
/var/lib/docker/containers/[container-id]/[container-id]-json.log
```

### 日志轮转

创建 `/etc/logrotate.d/xuanji`:

```
/var/log/xuanji/*.log {
    daily
    rotate 30
    compress
    delaycompress
    missingok
    notifempty
    create 0644 xuanji xuanji
}
```

### 监控指标

```bash
# 查看指标
curl http://localhost:9090/metrics

# 关键指标
- http_requests_total          # HTTP请求总数
- http_request_duration_seconds # 请求处理时间
- shopify_api_calls_total      # Shopify API调用次数
- amazon_api_calls_total       # Amazon API调用次数
```

---

## 备份与恢复

### 自动备份

```bash
# 添加到crontab
crontab -e

# 每天凌晨2点备份
0 2 * * * /opt/xuanji/scripts/backup.sh
```

备份脚本 `scripts/backup.sh`:

```bash
#!/bin/bash
BACKUP_DIR=/backup/xuanji
DATE=$(date +%Y%m%d)

# 备份数据库
mkdir -p $BACKUP_DIR
cp /opt/xuanji/xuanji.db $BACKUP_DIR/xuanji_$DATE.db

# 备份配置
tar czf $BACKUP_DIR/config_$DATE.tar.gz /opt/xuanji/config

# 保留30天
find $BACKUP_DIR -mtime +30 -delete
```

### 恢复数据

```bash
# 停止服务
sudo systemctl stop xuanji

# 恢复数据库
cp /backup/xuanji/xuanji_20260228.db /opt/xuanji/xuanji.db

# 启动服务
sudo systemctl start xuanji
```

---

## 常见问题

### Q: 服务启动失败

```bash
# 检查日志
tail -f /var/log/xuanji/error.log

# 检查端口占用
netstat -tlnp | grep 8000

# 检查配置
python -c "from config.settings import settings; print(settings)"
```

### Q: Shopify API连接失败

```bash
# 检查Token是否过期
curl -H "X-Shopify-Access-Token: $TOKEN" \
  https://newqz-store.myshopify.com/admin/api/2024-10/shop.json

# 检查网络
ping newqz-store.myshopify.com
```

### Q: 内存占用过高

```bash
# 查看内存使用
ps aux | grep xuanji

# 重启服务
sudo systemctl restart xuanji
```

---

## 升级指南

### 小版本升级

```bash
cd /opt/xuanji
git pull origin main
pip install -r requirements.txt
sudo systemctl restart xuanji
```

### 大版本升级

1. 备份数据
2. 阅读CHANGELOG
3. 测试环境验证
4. 生产环境灰度发布
5. 全量发布

---

**最后更新**: 2026-02-28 by 千影
