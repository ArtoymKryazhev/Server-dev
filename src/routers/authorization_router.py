from typing import Annotated

from fastapi import Depends

from src.builtin_types import CustomLogger
from src.controllers import AuthorizationController
from src.dependencies import get_authorization_controller
from src.schemas.requests import LoginRequestSchema
from src.schemas.responses import TokensResponse

from .custom_router import CustomRouter

web_authorization_router = CustomRouter(
    router_prefix='/authorization',
    name='Авторизация',
    description='Методы для работы с авторизацией',
    deprecated=False,
    has_authentication=False,
)


@web_authorization_router.api_router.post(
    path='/login',
    summary='Вход пользователя',
    response_model=TokensResponse,
)
async def user_login(
        login_request: LoginRequestSchema,
        authorization_controller: Annotated[AuthorizationController, Depends(get_authorization_controller)],
) -> TokensResponse:
    """Вход пользователя в приложение."""
    CustomLogger.info('User login')
    return await authorization_controller.login_user(login_request=login_request)
