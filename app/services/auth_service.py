"""
账号相关业务服务。

为什么单独放在服务层：
1. 控制器只处理请求和响应，不直接操作密码逻辑
2. 后续如果加短信登录、邮箱验证码、第三方登录，可以继续扩展这里
"""

from werkzeug.security import check_password_hash, generate_password_hash

from app.repositories.user_repository import UserRepository


class AuthService:
    """
    账号系统核心服务。
    """

    @staticmethod
    def register(email: str, nickname: str, password: str):
        """
        注册用户。
        """

        existing_user = UserRepository.get_by_email(email)
        if existing_user:
            raise ValueError("该邮箱已注册，请直接登录")

        password_hash = generate_password_hash(password)
        return UserRepository.create(email=email, nickname=nickname, password_hash=password_hash)

    @staticmethod
    def login(email: str, password: str):
        """
        校验登录。
        """

        user = UserRepository.get_by_email(email)
        if not user or not check_password_hash(user.password_hash, password):
            raise ValueError("邮箱或密码错误")
        return user
