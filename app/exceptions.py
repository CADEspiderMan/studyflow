class TaskNotFoundError(Exception):
    """请求的任务不存在."""
    pass

class UserAlreadyExistsError(Exception):
    """注册邮箱已存在。"""
    pass

class InvalidTokenError(Exception):
    """访问令牌无效或已过期"""
    pass