# 部署指南

## 快速开始（Windows）

### 方式一：使用启动脚本（推荐）

1. **准备MySQL数据库**
```bash
# 登录MySQL
mysql -u root -p

# 执行初始化脚本
source init_db.sql
```

2. **配置环境变量**
```bash
# 复制环境变量模板
copy .env.example .env

# 编辑.env文件，修改数据库配置
notepad .env
```

3. **启动系统**
```bash
# 双击 start.bat 或在命令行执行
start.bat
```

### 方式二：手动安装

1. **创建虚拟环境**
```bash
python -m venv venv
venv\Scripts\activate
```

2. **安装依赖**
```bash
pip install -r requirements.txt
```

3. **初始化数据库**
```bash
mysql -u root -p < init_db.sql
```

4. **配置环境变量**
```bash
copy .env.example .env
# 编辑.env文件
```

5. **启动系统**
```bash
python run.py
```

## 快速开始（Linux/Mac）

### 方式一：使用启动脚本（推荐）

1. **准备MySQL数据库**
```bash
mysql -u root -p < init_db.sql
```

2. **配置环境变量**
```bash
cp .env.example .env
vim .env  # 或使用其他编辑器
```

3. **启动系统**
```bash
chmod +x start.sh
./start.sh
```

### 方式二：手动安装

1. **创建虚拟环境**
```bash
python3 -m venv venv
source venv/bin/activate
```

2. **安装依赖**
```bash
pip install -r requirements.txt
```

3. **初始化数据库**
```bash
mysql -u root -p < init_db.sql
```

4. **配置环境变量**
```bash
cp .env.example .env
nano .env  # 或使用vim
```

5. **启动系统**
```bash
python run.py
```

## 生产环境部署

### 使用Gunicorn（推荐）

1. **安装Gunicorn**
```bash
pip install gunicorn
```

2. **创建启动脚本**
```bash
# gunicorn_start.sh
gunicorn -w 4 -b 0.0.0.0:5000 "api_server:create_app()"
```

3. **设置为系统服务**
```bash
# /etc/systemd/system/traffic-analysis.service
[Unit]
Description=Traffic Analysis System
After=network.target

[Service]
User=www-data
WorkingDirectory=/path/to/project
Environment="PATH=/path/to/project/venv/bin"
ExecStart=/path/to/project/venv/bin/gunicorn -w 4 -b 127.0.0.1:5000 "api_server:create_app()"

[Install]
WantedBy=multi-user.target
```

4. **启动服务**
```bash
sudo systemctl start traffic-analysis
sudo systemctl enable traffic-analysis
```

### 使用Nginx反向代理

1. **安装Nginx**
```bash
sudo apt install nginx
```

2. **配置Nginx**
```nginx
# /etc/nginx/sites-available/traffic-analysis

server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }

    location /static {
        alias /path/to/project/static;
        expires 30d;
    }
}
```

3. **启用配置**
```bash
sudo ln -s /etc/nginx/sites-available/traffic-analysis /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

### 使用Docker部署

1. **创建Dockerfile**
```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5000

CMD ["python", "run.py"]
```

2. **创建docker-compose.yml**
```yaml
version: '3'

services:
  web:
    build: .
    ports:
      - "5000:5000"
    environment:
      - DB_HOST=db
      - DB_USER=root
      - DB_PASSWORD=password
      - DB_NAME=traffic_analysis
    depends_on:
      - db

  db:
    image: mysql:8.0
    environment:
      - MYSQL_ROOT_PASSWORD=password
      - MYSQL_DATABASE=traffic_analysis
    volumes:
      - mysql_data:/var/lib/mysql
      - ./init_db.sql:/docker-entrypoint-initdb.d/init.sql

volumes:
  mysql_data:
```

3. **启动容器**
```bash
docker-compose up -d
```

## 性能优化

### 1. 数据库优化

```sql
-- 添加索引
CREATE INDEX idx_accident_time ON accidents(accident_time);
CREATE INDEX idx_latitude_longitude ON accidents(latitude, longitude);
CREATE INDEX idx_cluster_id ON accidents(cluster_id);

-- 启用查询缓存
SET GLOBAL query_cache_type = ON;
SET GLOBAL query_cache_size = 268435456;
```

### 2. 应用优化

- 使用Redis缓存热点数据
- 启用Gzip压缩
- 优化数据库查询
- 使用CDN加速静态资源

### 3. 系统监控

使用Supervisor管理进程：

```ini
# /etc/supervisor/conf.d/traffic-analysis.conf
[program:traffic-analysis]
command=/path/to/venv/bin/gunicorn -w 4 -b 127.0.0.1:5000 "api_server:create_app()"
directory=/path/to/project
user=www-data
autostart=true
autorestart=true
stderr_logfile=/var/log/traffic-analysis.err.log
stdout_logfile=/var/log/traffic-analysis.out.log
```

## 备份策略

### 数据库备份

```bash
#!/bin/bash
# backup.sh

BACKUP_DIR="/backup/traffic-analysis"
DATE=$(date +%Y%m%d_%H%M%S)

# 备份数据库
mysqldump -u root -p traffic_analysis > $BACKUP_DIR/db_$DATE.sql

# 压缩备份文件
gzip $BACKUP_DIR/db_$DATE.sql

# 删除7天前的备份
find $BACKUP_DIR -name "db_*.sql.gz" -mtime +7 -delete
```

### 定时备份

```bash
# 添加到crontab
crontab -e

# 每天凌晨3点执行备份
0 3 * * * /path/to/backup.sh
```

## 安全配置

### 1. 防火墙设置

```bash
# Ubuntu/Debian
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw enable
```

### 2. SSL证书（Let's Encrypt）

```bash
# 安装certbot
sudo apt install certbot python3-certbot-nginx

# 获取证书
sudo certbot --nginx -d your-domain.com

# 自动续期
sudo certbot renew --dry-run
```

### 3. 安全配置

```python
# config.py
class ProductionConfig(Config):
    DEBUG = False
    TESTING = False
    
    # 启用HTTPS
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    
    # CSRF保护
    WTF_CSRF_ENABLED = True
```

## 故障排查

### 1. 查看日志

```bash
# 应用日志
tail -f /var/log/traffic-analysis.out.log

# Nginx日志
tail -f /var/log/nginx/access.log
tail -f /var/log/nginx/error.log

# MySQL日志
tail -f /var/log/mysql/error.log
```

### 2. 常见问题

**问题1：数据库连接失败**
```bash
# 检查MySQL服务状态
sudo systemctl status mysql

# 检查防火墙
sudo ufw status

# 测试连接
mysql -h localhost -u root -p
```

**问题2：端口被占用**
```bash
# 查看端口占用
netstat -tuln | grep 5000

# 杀死占用进程
kill -9 <PID>
```

**问题3：权限问题**
```bash
# 修改文件权限
chmod -R 755 /path/to/project
chown -R www-data:www-data /path/to/project
```

## 升级指南

### 1. 备份数据

```bash
# 备份数据库
mysqldump -u root -p traffic_analysis > backup.sql

# 备份代码
tar -czf backup_code.tar.gz /path/to/project
```

### 2. 更新代码

```bash
git pull origin main
```

### 3. 更新依赖

```bash
pip install -r requirements.txt --upgrade
```

### 4. 数据库迁移

```bash
# 如有新的表结构变更
mysql -u root -p traffic_analysis < migration.sql
```

### 5. 重启服务

```bash
sudo systemctl restart traffic-analysis
```

## 联系支持

如遇到问题，请：
1. 查看日志文件
2. 检查GitHub Issues
3. 联系技术支持团队

---

**祝您部署成功！** 🎉

