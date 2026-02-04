# 云端博客系统

一个轻量、现代化的博客系统，适合部署在云服务器上。包含公开博客页面、评论系统以及后台文章管理。

## 功能亮点
- 文章发布/编辑/删除/草稿管理
- 评论系统（访客可留言）
- 现代化 UI（Tailwind CDN）
- SQLite 数据库（零依赖部署）
- 支持封面图、摘要、自定义链接

## 快速开始

```bash
cd app
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

浏览器访问：`http://localhost:5000`

### 管理员账号
默认账号为 `admin`，默认密码为 `admin123`。
可通过环境变量修改：

```bash
export ADMIN_USERNAME=yourname
export ADMIN_PASSWORD=yourpassword
export SECRET_KEY=yoursecret
```

## 目录结构
```
app/
  app.py
  requirements.txt
  templates/
  instance/
```

## 部署建议
- 使用 `gunicorn` 运行 Flask 应用
- 结合 Nginx 反向代理并绑定域名
- 通过环境变量配置管理员账号与密钥

```bash
gunicorn -w 2 -b 0.0.0.0:5000 app:create_app()
```
