# Django 后台管理系统 - 项目说明文档

## 项目简介

本项目是一个基于 Django 框架开发的轻量级后台管理系统，核心功能包含用户认证（登录 / 注销 / 注册）、管理员管理、普通用户管理、验证码校验、IP 记录、数据分页等模块。系统采用 ModelForm 简化表单处理，自定义分页组件实现数据分页展示，支持密码加密存储、验证码防刷等安全特性，适用于中小型后台管理场景的快速搭建。

## 技术栈

- **后端框架**：Django 4.x+（兼容 Django 3.x）
- **核心依赖**：Pillow（验证码图片生成）、hashlib（密码 MD5 加密）
- **前端**：Bootstrap（表单样式、分页组件）
- **数据库**：默认 SQLite（可替换为 MySQL/PostgreSQL）

## 快速开始

### 1. 环境准备

#### 1.1 安装 Python

确保本地安装 Python 3.8+ 版本，推荐使用虚拟环境隔离依赖：

```
# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Windows
venv\Scripts\activate
# Mac/Linux
source venv/bin/activate
```

#### 1.2 安装依赖

```
pip install django==4.2.7 pillow
```

### 2. 项目结构（核心文件说明）

```
myproject/
├── myproject/                # 项目核心配置目录
│   ├── __init__.py
│   ├── asgi.py               # ASGI 配置（异步服务）
│   ├── settings.py           # 全局配置（数据库、应用、中间件等）
│   ├── urls.py               # 总路由配置
│   └── wsgi.py               # WSGI 配置（同步服务）
├── app01/                    # 业务应用模块
│   ├── middleware/           # 自定义中间件
│   ├── migrations/           # 数据库迁移文件
│   ├── static/               # 静态资源（CSS/JS/图片）
│   ├── templates/            # HTML 模板文件
│   ├── utils/                # 通用工具类（加密、分页、表单等）
│   ├── views/                # 业务视图（按模块拆分：账号、用户、管理员等）
│   ├── __init__.py
│   ├── admin.py              # 后台管理配置
│   ├── apps.py               # 应用配置
│   ├── models.py             # 数据库模型（ORM 定义）
│   └── tests.py              # 单元测试
├── __init__.py
├── manage.py                 # Django 命令行工具（启动、迁移等）
├── db.sqlite3                # SQLite 数据库文件
├── Monaco.ttf                # 字体文件
└── README.md                 # 项目说明文档
```

### 3. 补充核心依赖文件

#### 3.1 数据模型（models.py）

需在 `app01/models.py` 中补充以下模型（系统核心依赖）：

```
from django.db import models

# 管理员模型
class Admin(models.Model):
    name = models.CharField(verbose_name="用户名", max_length=32, unique=True)
    password = models.CharField(verbose_name="密码", max_length=64)
    create_time = models.DateTimeField(verbose_name="创建时间", auto_now_add=True)

    def __str__(self):
        return self.name

# 普通用户模型
class UserInfo(models.Model):
    gender_choices = (
        (1, "男"),
        (2, "女"),
    )
    name = models.CharField(verbose_name="用户名", max_length=32, unique=True)
    password = models.CharField(verbose_name="密码", max_length=64)
    age = models.IntegerField(verbose_name="年龄", null=True, blank=True)
    account = models.DecimalField(verbose_name="账户余额", max_digits=10, decimal_places=2, default=0)
    create_time = models.DateTimeField(verbose_name="创建时间", auto_now_add=True)
    gender = models.SmallIntegerField(verbose_name="性别", choices=gender_choices, null=True, blank=True)
    depart = models.ForeignKey(verbose_name="部门", to="Department", on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return self.name

# 部门模型（用户关联）
class Department(models.Model):
    title = models.CharField(verbose_name="部门名称", max_length=32, unique=True)

    def __str__(self):
        return self.title

# IP 登录记录模型
class IP(models.Model):
    ip_address = models.CharField(verbose_name="IP地址", max_length=32)
    login_time = models.DateTimeField(verbose_name="登录时间", auto_now_add=True)

    def __str__(self):
        return self.ip_address
```

#### 3.2 模板文件（templates）

需创建以下核心模板文件（基础结构）：

- `login.html`：登录页面（包含用户名、密码、验证码表单）
- `admin_list.html`：管理员列表页（分页展示、搜索、增删改查按钮）
- `user_list.html`：普通用户列表页（同上）
- `change.html`：管理员 / 用户新增 / 编辑通用页面
- `user_edit.html`：用户编辑页面
- `user_model_form_add.html`：用户新增页面
- `initial.html`：登录后默认首页

**模板示例（login.html 核心片段）**：

```
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <title>登录</title>
    <link rel="stylesheet" href="https://cdn.bootcdn.net/ajax/libs/twitter-bootstrap/4.6.1/css/bootstrap.min.css">
</head>
<body>
<div class="container">
    <div class="row justify-content-center mt-5">
        <div class="col-md-6">
            <div class="card">
                <div class="card-header">用户登录</div>
                <div class="card-body">
                    <form method="post">
                        {% csrf_token %}
                        {% for field in form %}
                            <div class="form-group">
                                <label>{{ field.label }}</label>
                                {{ field }}
                                {% if field.errors %}
                                    <div class="text-danger">{{ field.errors.0 }}</div>
                                {% endif %}
                            </div>
                        {% endfor %}
                        <div class="form-group">
                            <label>验证码</label>
                            <div class="row">
                                <div class="col-md-8">
                                    {{ form.code }}
                                </div>
                                <div class="col-md-4">
                                    <img src="/image/code/" alt="验证码" onclick="this.src='/image/code/?t='+Math.random()">
                                </div>
                            </div>
                        </div>
                        <button type="submit" class="btn btn-primary">登录</button>
                    </form>
                </div>
            </div>
        </div>
    </div>
</div>
</body>
</html>
```

### 4. 项目配置

#### 4.1 路由配置（urls.py）

在项目根路由 `urls.py` 中添加以下路由：

```
from django.contrib import admin
from django.urls import path
from app01 import account, admin as app_admin, user, initial

urlpatterns = [
    # 系统默认后台
    path('admin/', admin.site.urls),
    # 登录/注销/注册
    path('login/', account.login),
    path('logout/', account.logout),
    path('register/', account.register),
    # 验证码
    path('image/code/', account.image_code),
    # 管理员管理
    path('admin/list/', app_admin.admin_list),
    path('admin/add/', app_admin.admin_add),
    path('admin/edit/<int:nid>/', app_admin.admin_edit),
    path('admin/delete/<int:nid>/', app_admin.admin_delete),
    path('admin/reset/<int:nid>/', app_admin.admin_reset),
    # 普通用户管理
    path('user/list/', user.user_list),
    path('user/add/', user.user_model_form_add),
    path('user/edit/<int:nid>/', user.user_edit),
    path('user/delete/<int:nid>/', user.user_delete),
    # 首页
    path('open/', initial.open),
]
```

#### 4.2 关键配置（settings.py）

确保以下配置已启用：

```
# 启用Session（默认已启用）
SESSION_ENGINE = 'django.contrib.sessions.backends.db'
# 加密密钥（必填，用于密码MD5加密）
SECRET_KEY = 'your-secret-key-here'  # 替换为随机字符串
# 模板目录配置
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],  # 确保模板目录正确
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]
# 应用注册
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'app01',  # 注册自定义应用
]
```

### 5. 启动项目

```
# 生成数据库迁移文件
python manage.py makemigrations

# 执行数据库迁移
python manage.py migrate

# 创建超级用户（可选，用于Django默认后台）
python manage.py createsuperuser

# 启动开发服务器
python manage.py runserver
```

启动后访问 `http://127.0.0.1:8000/login/` 即可进入登录页面。

## 核心功能使用说明

### 1. 登录功能

#### 1.1 登录流程

1. 访问 `http://127.0.0.1:8000/login/`，输入用户名、密码、验证码；

2. 系统验证：

   - 验证码校验（与 Session 中存储的验证码对比，忽略大小写）；
   - 密码校验（前端明文密码 → MD5 加密 → 与数据库加密密码对比）；
   - 支持管理员 / 普通用户两种身份登录，分别跳转至 `/admin/list/` 和 `/open/`；

   

3. 登录成功后记录客户端 IP 到 `IP` 表，并统计该 IP 近 24 小时登录次数；

4. Session 有效期 7 天，验证码有效期 60 秒。

#### 1.2 验证码说明

- 验证码由 5 位数字 / 大写字母随机组成；
- 包含干扰点、干扰线、滤镜增强，防止机器识别；
- 点击验证码图片可刷新（前端通过随机数避免缓存）。

### 2. 管理员管理

#### 2.1 管理员列表

- 访问 `http://127.0.0.1:8000/admin/list/`（需管理员登录）；
- 支持用户名模糊搜索、分页展示；
- 分页组件支持 “首页 / 上一页 / 下一页 / 尾页” 及自定义页码跳转。

#### 2.2 新增 / 编辑 / 删除管理员

- 新增：点击 “新增管理员”，填写用户名、密码、确认密码（密码自动 MD5 加密）；
- 编辑：仅支持修改用户名（密码需通过 “重置密码” 功能修改）；
- 删除：直接删除选中管理员，无二次确认（可根据需求添加）；
- 重置密码：强制修改管理员密码，需输入新密码 + 确认密码，且不能与原密码一致。

### 3. 普通用户管理

#### 3.1 用户列表

- 访问 `http://127.0.0.1:8000/user/list/`；
- 支持用户名模糊搜索、分页展示；
- 展示字段：用户名、年龄、账户余额、创建时间、性别、所属部门（关联 Department 表）。

#### 3.2 新增 / 编辑 / 删除用户

- 新增：填写用户信息（密码自动 MD5 加密，需确认密码）；
- 编辑：支持修改所有字段，保留原数据回显；
- 删除：直接删除选中用户。

### 4. 注销功能

- 登录后点击注销（需前端添加注销按钮，指向 `/logout/`）；
- 清空当前 Session，跳转回登录页。

### 5. 注册功能

- 访问 `http://127.0.0.1:8000/register/`；
- 填写普通用户信息，注册成功后跳转至用户列表页。

## 安全特性

1. **密码加密**：所有密码通过 MD5+SECRET_KEY 加密存储，无明文泄露风险；
2. **验证码防刷**：验证码有效期 60 秒，每次请求生成新验证码，缓存控制禁止缓存；
3. **Session 安全**：登录态存储在 Session，有效期 7 天，支持自动过期；
4. **IP 记录**：记录登录 IP，可扩展实现 IP 黑名单 / 登录频率限制；
5. **表单校验**：前端 Bootstrap 样式校验 + 后端 ModelForm 数据校验，防止非法数据提交。

## 扩展与定制

### 1. 替换数据库

将默认 SQLite 替换为 MySQL：

```
# 安装MySQL驱动
pip install mysqlclient
```

修改 `settings.py`：

```
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'django_admin',  # 数据库名
        'USER': 'root',          # 用户名
        'PASSWORD': '123456',    # 密码
        'HOST': '127.0.0.1',     # 主机
        'PORT': '3306',          # 端口
        'CHARSET': 'utf8mb4',    # 字符集
    }
}
```

### 2. 自定义验证码样式

修改 `utils/code.py` 中的 `check_code` 函数：

- 调整 `width/height` 修改验证码图片尺寸；
- 修改 `char_length` 调整验证码字符数；
- 调整干扰点 / 线 / 圆圈数量，修改滤镜效果；
- 更换字体文件（需将字体文件放入项目根目录）。

### 3. 扩展分页功能

修改 `utils/pagination.py` 中的 `Pagination` 类：

- 调整 `page_size` 修改每页展示条数；
- 调整 `plus` 修改页码展示范围（默认前后 5 页）；
- 扩展 HTML 样式，适配不同前端框架。

## 常见问题

1. **验证码图片不显示**：

   - 检查 Pillow 是否安装成功：`pip list | grep pillow`；
   - 检查字体文件是否存在（代码中兼容无字体场景，自动降级为默认字体）；
   - 检查路由配置是否正确（`/image/code/` 指向 `account.image_code`）。

   

2. **登录提示 “用户名或密码错误”**：

   - 确认密码加密逻辑一致（注册 / 登录均使用 encrypt.py 中的 md5 函数）；
   - 检查数据库中密码是否为 MD5 加密后的字符串；
   - 确认管理员 / 用户数据是否存在于对应表中。

   

3. **分页组件样式异常**：

   - 确保前端引入 Bootstrap CSS；
   - 检查模板中分页代码是否正确（`<ul class="pagination">{{ page_string }}</ul>`）。

## 许可证

本项目为开源学习项目，可自由修改、分发，仅限非商业用途。

## 后续优化建议

1. 添加登录失败次数限制，防止暴力破解；
2. 完善前端页面，添加权限控制（如管理员 / 普通用户权限区分）；
3. 增加日志记录，记录登录 / 操作日志；
4. 支持手机号 / 邮箱登录，添加密码找回功能；
5. 优化分页组件，支持自定义每页条数；
6. 增加数据导出功能（Excel/CSV）。