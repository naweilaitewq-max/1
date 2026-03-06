# 🐳 Docker 部署指南

## 快速开始

### 1. 安装 Docker

确保已安装 Docker 和 Docker Compose：

```bash
# 检查Docker版本
docker --version
docker-compose --version
```

### 2. 配置环境变量

```bash
# 复制环境变量模板（可选）
cp .env.example .env

# 编辑环境变量（可选，有默认值）
nano .env
```

### 3. 启动系统

```bash
# 构建并启动所有服务
docker-compose up -d

# 查看日志
docker-compose logs -f

# 查看运行状态
docker-compose ps
```

### 4. 访问系统

- 应用地址: http://localhost
- 或: http://localhost:5000（直接访问）
- 管理页面: http://localhost/manage

## 📦 服务说明

### 服务列表

| 服务 | 端口 | 说明 |
|------|------|------|
| db | 3306 | MySQL数据库 |
| web | 5000 | Flask应用 |
| nginx | 80 | 反向代理（可选） |

### 数据持久化

系统使用Docker卷持久化数据：

- `mysql_data`: 数据库数据
- `./uploads`: 上传文件
- `./reports`: 生成的报告

## 🔧 常用命令

### 启动和停止

```bash
# 启动服务
docker-compose up -d

# 停止服务
docker-compose down

# 重启服务
docker-compose restart

# 停止并删除所有数据
docker-compose down -v
```

### 查看日志

```bash
# 查看所有服务日志
docker-compose logs

# 查看特定服务日志
docker-compose logs web
docker-compose logs db

# 实时跟踪日志
docker-compose logs -f web
```

### 进入容器

```bash
# 进入Web容器
docker-compose exec web bash

# 进入MySQL容器
docker-compose exec db bash

# 在Web容器中执行Python命令
docker-compose exec web python -c "print('Hello')"
```

### 数据库操作

```bash
# 连接到MySQL
docker-compose exec db mysql -u root -p

# 备份数据库
docker-compose exec db mysqldump -u root -p traffic_analysis > backup.sql

# 恢复数据库
docker-compose exec -T db mysql -u root -p traffic_analysis < backup.sql
```

## 🚀 生产环境部署

### 1. 修改配置

编辑 `docker-compose.yml`：

```yaml
web:
  environment:
    FLASK_ENV: production
    FLASK_DEBUG: "False"
    SECRET_KEY: "your-strong-secret-key"
```

### 2. 使用 Nginx

```bash
# 启动包括Nginx的完整配置
docker-compose up -d

# Nginx会在80端口提供服务
```

### 3. SSL证书（可选）

修改 `docker-compose.yml` 添加证书挂载：

```yaml
nginx:
  volumes:
    - ./nginx.conf:/etc/nginx/nginx.conf:ro
    - ./ssl:/etc/nginx/ssl:ro  # SSL证书目录
  ports:
    - "80:80"
    - "443:443"  # HTTPS端口
```

### 4. 环境变量安全

不要在 `docker-compose.yml` 中直接写敏感信息，使用 `.env` 文件：

```env
DB_PASSWORD=your_strong_password
SECRET_KEY=your_secret_key
```

然后在 `docker-compose.yml` 中引用：

```yaml
environment:
  DB_PASSWORD: ${DB_PASSWORD}
  SECRET_KEY: ${SECRET_KEY}
```

## 📊 监控和维护

### 资源使用

```bash
# 查看资源使用情况
docker stats

# 查看容器详细信息
docker-compose ps -a
```

### 日志管理

```bash
# 限制日志大小（在docker-compose.yml中）
logging:
  driver: "json-file"
  options:
    max-size: "10m"
    max-file: "3"
```

### 定期备份

创建备份脚本 `backup.sh`：

```bash
#!/bin/bash
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="backups"

mkdir -p $BACKUP_DIR

# 备份数据库
docker-compose exec -T db mysqldump -u root -ptraffic123456 traffic_analysis \
  > $BACKUP_DIR/db_backup_$DATE.sql

# 压缩备份
gzip $BACKUP_DIR/db_backup_$DATE.sql

# 删除7天前的备份
find $BACKUP_DIR -name "db_backup_*.sql.gz" -mtime +7 -delete

echo "备份完成: $BACKUP_DIR/db_backup_$DATE.sql.gz"
```

## 🔍 故障排查

### 服务无法启动

```bash
# 查看详细日志
docker-compose logs web

# 检查端口占用
netstat -tulpn | grep 5000
netstat -tulpn | grep 3306

# 重新构建
docker-compose build --no-cache
docker-compose up -d
```

### 数据库连接失败

```bash
# 检查数据库是否就绪
docker-compose exec db mysqladmin ping -h localhost -u root -p

# 查看数据库日志
docker-compose logs db

# 重启数据库
docker-compose restart db
```

### 容器内部调试

```bash
# 进入容器
docker-compose exec web bash

# 测试数据库连接
python -c "from database import db; print('DB OK')"

# 查看环境变量
env | grep DB_
```

## 🎯 性能优化

### 1. 调整资源限制

```yaml
web:
  deploy:
    resources:
      limits:
        cpus: '2'
        memory: 2G
      reservations:
        cpus: '1'
        memory: 1G
```

### 2. 使用生产级WSGI服务器

修改 `Dockerfile`：

```dockerfile
# 安装 gunicorn
RUN pip install gunicorn

# 修改启动命令
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "run:app"]
```

### 3. Redis缓存（可选）

添加Redis服务：

```yaml
redis:
  image: redis:alpine
  container_name: traffic_analysis_redis
  ports:
    - "6379:6379"
```

## 📝 更新系统

```bash
# 拉取最新代码
git pull

# 重新构建并启动
docker-compose build
docker-compose up -d

# 查看更新状态
docker-compose ps
```

## 🛑 完全清理

```bash
# 停止并删除所有容器、网络、卷
docker-compose down -v

# 删除所有镜像
docker-compose down --rmi all

# 清理系统
docker system prune -a
```

## 💡 提示

1. **首次启动慢**: 需要下载镜像和构建，请耐心等待
2. **数据持久化**: 使用 `-v` 标志会删除所有数据，请谨慎
3. **日志管理**: 定期清理日志文件，避免占用过多磁盘空间
4. **安全性**: 生产环境务必修改默认密码
5. **备份**: 定期备份数据库和重要文件

---

**部署愉快！** 🎉

