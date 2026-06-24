"""
项目启动入口。

为什么要单独保留 run.py：
1. 让 Flask 启动入口足够明确，便于新手理解。
2. 生产环境可以切换到 gunicorn 等 WSGI 服务，而不影响应用工厂结构。
"""

from app import create_app


# 创建 Flask 应用实例。
app = create_app()


if __name__ == "__main__":
    # 本地开发环境直接启动。
    app.run(
        host=app.config["HOST"],
        port=app.config["PORT"],
        debug=app.config["DEBUG"],
    )
