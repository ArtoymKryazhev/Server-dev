from typing import Annotated

from fastapi import BackgroundTasks
from fastapi import Depends

from src.background_tasks import send_login_email_message_task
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
        background_tasks: BackgroundTasks,
) -> TokensResponse:
    """Вход пользователя в приложение."""
    CustomLogger.info('User login')
    token_response, username, email = await authorization_controller.login_user(login_request=login_request)
    background_tasks.add_task(
        send_login_email_message_task,
        email_to=email,
        username=username,
    )
    return token_response
