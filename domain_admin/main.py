# -*- coding: utf-8 -*-
from __future__ import print_function, unicode_literals, absolute_import, division

import os
import traceback

from flask import request, make_response, send_file
from flask_cors import CORS
from werkzeug.middleware.proxy_fix import ProxyFix

from domain_admin import compat
from domain_admin.log import logger
from domain_admin.config import TEMP_DIR, APP_MODE, PUBLIC_DIR
from domain_admin.model.base_model import db
from domain_admin.model.database import init_database
from domain_admin.router import api_map, permission
from domain_admin.service import scheduler_service, system_service
from domain_admin.service import version_service
from domain_admin.utils.flask_ext import handler
from domain_admin.utils.flask_ext import register
from domain_admin.utils.flask_ext.flask_app import FlaskApp
from domain_admin.utils.whois_util import whois_util

app = FlaskApp(
    import_name=__name__,
    static_folder="public",
    static_url_path="/"
)


@app.after_request
def after_request(response):
    """设置CORS响应头"""
    origin = request.headers.get('Origin')
    # 开发模式下，允许localhost和127.0.0.1的所有端口
    if APP_MODE == 'development' and origin:
        if origin.startswith('http://localhost:') or origin.startswith('http://127.0.0.1:'):
            response.headers.set('Access-Control-Allow-Origin', origin)
            response.headers.set('Access-Control-Allow-Credentials', 'true')
            response.headers.set('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, OPTIONS')
            response.headers.set('Access-Control-Allow-Headers', 'Content-Type, X-Token, X-Language')
    return response


@app.before_request
def before_request():
    """跨域请求会出现options，直接返回即可"""
    if request.method == 'OPTIONS':
        response = make_response()
        # 响应的有效时间，单位是【秒】
        response.headers.set('Access-Control-Max-Age', 60 * 30)
        # 允许的源
        origin = request.headers.get('Origin')
        # 开发模式下，允许localhost和127.0.0.1的所有端口
        if APP_MODE == 'development' and origin:
            if origin.startswith('http://localhost:') or origin.startswith('http://127.0.0.1:'):
                response.headers.set('Access-Control-Allow-Origin', origin)
                response.headers.set('Access-Control-Allow-Credentials', 'true')
        response.headers.set('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, OPTIONS')
        response.headers.set('Access-Control-Allow-Headers', 'Content-Type, X-Token, X-Language')
        return response

    permission.parse_token()

    db.connect(reuse_if_open=True)


@app.teardown_request
def teardown_request(exc):
    if not db.is_closed():
        db.close()


@app.get('/')
def index():
    """
    静态首页
    :return:
    """
    index_path = os.path.join(PUBLIC_DIR, 'index.html')
    if os.path.exists(index_path):
        return send_file(index_path)
    else:
        return '''
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <title>Domain Admin - 后端服务运行中</title>
            <style>
                body { font-family: Arial, sans-serif; text-align: center; padding: 50px; }
                h1 { color: #333; }
                p { color: #666; line-height: 1.6; }
                .info { background: #f0f0f0; padding: 20px; border-radius: 5px; margin: 20px auto; max-width: 600px; }
                a { color: #007bff; text-decoration: none; }
                a:hover { text-decoration: underline; }
            </style>
        </head>
        <body>
            <h1>Domain Admin 后端服务</h1>
            <div class="info">
                <p>✅ 后端API服务已成功启动！</p>
                <p>前端页面文件未找到，这是因为前端代码在单独的仓库中。</p>
                <p>您可以：</p>
                <ul style="text-align: left; display: inline-block;">
                    <li>访问 <a href="/api/">API接口文档</a></li>
                    <li>访问 <a href="/test">测试接口</a> 验证服务是否正常</li>
                    <li>下载前端代码并部署到 <code>domain_admin/public/</code> 目录</li>
                </ul>
                <p style="margin-top: 20px;">
                    <small>前端项目地址请参考 README.md 文件</small>
                </p>
            </div>
        </body>
        </html>
        '''


@app.get('/m/')
def mobile():
    """
    移动端首页
    :return:
    """
    mobile_path = os.path.join(PUBLIC_DIR, 'm', 'index.html')
    if os.path.exists(mobile_path):
        return send_file(mobile_path)
    else:
        return index()  # 返回桌面版提示


@app.get('/test')
def app_hello():
    """
    测试页
    :return:
    """
    return 'hello'


@app.get('/temp/<path:filename>')
def temp(filename):
    """临时文件"""
    return send_file(compat.safe_join(TEMP_DIR, filename))


def init_app(flask_app):
    """
    初始化app
    :param flask_app:
    :return:
    """
    logger.info('init_app')

    # 注册路由
    register.register_app_routers(flask_app, api_map.routes)

    # 全局异常捕获，也相当于一个视图函数
    flask_app.register_error_handler(Exception, handler.error_handler)

    flask_app.wsgi_app = ProxyFix(flask_app.wsgi_app)

    # 允许跨域 - 开发环境允许所有源，生产环境应限制特定域名
    if APP_MODE == 'development':
        # 开发模式：允许所有源（包括localhost和127.0.0.1的所有端口）
        # 注意：origins='*' 不能与 supports_credentials=True 同时使用
        # 所以我们需要在 before_request 中动态设置
        CORS(flask_app, 
             supports_credentials=True,
             allow_headers=['Content-Type', 'X-Token', 'X-Language'],
             methods=['GET', 'POST', 'PUT', 'DELETE', 'OPTIONS'],
             expose_headers=['Content-Type'])
    else:
        # 生产模式：使用默认配置
        CORS(flask_app, supports_credentials=True)

    # 初始化数据库
    init_database()

    # fixed: peewee.OperationalError: no such table: tb_version
    # ref: https://github.com/coleifer/peewee/issues/2095
    # 初始化完数据库和表之后等待写入完成
    # time.sleep(0.01)

    # 版本自动升级
    version_service.update_version()

    if APP_MODE == 'production':
        # 启动定时器
        scheduler_service.init_scheduler()

    # 初始化全局常量配置
    system_service.init_system_config(flask_app)

    # 尝试更新whois_servers文件
    # try:
    #     whois_util.update_whois_servers()
    # except Exception as e:
    #     if APP_MODE == 'development':
    #         logger.error(traceback.format_exc())


init_app(app)
