class TaskNotFoundError(Exception):
    """请求的任务不存在."""
    pass

class UserAlreadyExistsError(Exception):
    """注册邮箱已存在。"""
    pass