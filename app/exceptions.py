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


class AIConfigError(AIError):       #       模型配置不合法
    pass


class AITimeoutError(AIError):      #   	网络请求超时 
    pass


class AIRequestError(AIError):      #   	网络通信或HTTP状态异常
    pass


class AIResponseError(AIError):     #		模型响应格式异常
    pass

class AIValidationError(AIError):   #	    用户输入的业务参数不合法
    pass

class AITruncatedError(AIError):
    pass