class TaskNotFoundError(Exception):
    """请求的任务不存在."""
    pass

class UserAlreadyExistsError(Exception):
    """注册邮箱已存在。"""
    pass

class InvalidTokenError(Exception):
    """访问令牌无效或已过期"""
    pass
class InvalidCredentialsError(Exception):
    """邮箱或密码错误，或账户不可用"""
    pass

class InactiveUserError(Exception):
    """账号已停用。"""

class AIError(Exception):
    pass


class AIConfigError(AIError):
    pass


class AITimeoutError(AIError):
    pass


class AIRequestError(AIError):
    pass


class AIResponseError(AIError):
    pass