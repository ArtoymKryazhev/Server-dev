from typing import Dict

from fastapi import HTTPException
from fastapi import status
from fastapi.security import OAuth2PasswordRequestForm

from src.builtin_types import CustomLogger
from src.exceptions import BaseCustomError
from src.interfaces.controllers import BaseControllerInterface
from src.repositories import AuthRepository
from src.schemas.responses import VerifyAccessTokenResponse


class AuthController(BaseControllerInterface):
    """Контроллер авторизации и аутентификации."""

    def __init__(self, authentication_repository: AuthRepository):
        self._auth_repository = authentication_repository

    async def login_by_userpass_in_swagger(
            self,
            form_data: OAuth2PasswordRequestForm,
            app_mount_path: str,
    ) -> Dict[str, str]:
        """Авторизация по логину и паролю.

        :param form_data: Данные формы авторизации в Swagger.
        :param app_mount_path: Путь монтирования приложения.
        :return: Словарь с access-токеном.
        :raise HTTPException: Если авторизация не удалась.
        """
        CustomLogger.info(message=f'Send login request, app_mount_path: {app_mount_path}')
        try:
            tokens_response = await self._auth_repository.login_by_userpass(
                form_data=form_data,
                app_mount_path=app_mount_path,
            )
            CustomLogger.info(message=f'Login request success, app_mount_path: {app_mount_path}')
            return {
                'access_token': tokens_response.access_token,
                'token_type': 'bearer',
            }
        except BaseCustomError as exc:
            CustomLogger.error(message=f'Login request failed: {exc}')
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail='Invalid authentication credentials',
            headers={
                'WWW-Authenticate': 'Bearer',
            },
        )

    async def verify_access_token(self, access_token: str, app_mount_path: str) -> VerifyAccessTokenResponse:
        """Проверка access-токена.

        :param access_token: Access-токен для проверки.
        :param app_mount_path: Путь монтирования приложения.
        :return: Информация о сессии.
        :raise InvalidAccessTokenError: Если access-токен недействителен.
        """
        CustomLogger.info(message=f'Send verify access token request, app_mount_path: {app_mount_path}')
        try:
            verify_access_token_response = await self._auth_repository.verify_access_token(
                access_token=access_token,
                app_mount_path=app_mount_path,
            )
            CustomLogger.info(message=f'Verify access token request success, app_mount_path: {app_mount_path}')
            return verify_access_token_response
        except BaseCustomError as exc:
            CustomLogger.error(message=f'Verify access token request failed: {exc}')
            raise exc
