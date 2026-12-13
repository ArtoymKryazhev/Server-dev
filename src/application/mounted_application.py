from typing import Dict
from typing import List
from typing import Optional

from fastapi import Depends
from fastapi import FastAPI
from fastapi import status
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from fastapi.middleware import Middleware
from fastapi.middleware.cors import CORSMiddleware
from fastapi.requests import Request
from fastapi.responses import JSONResponse
from fastapi.security import OAuth2PasswordBearer
from fastapi.security.oauth2 import OAuth2PasswordRequestForm
from pydantic import ValidationError as PydanticValidationError

from settings import app_settings
from src.builtin_types import SessionMiddleware
from src.controllers import AuthController
from src.exceptions import BaseResponseError
from src.repositories import AuthRepository
from src.routers import CustomRouter
from src.utils import JsonResponseMapper
from src.utils import SessionManager


class MountedApplication:
    """Монтируемое FastAPI приложение."""

    SWAGGER_ROUTER_PREFIX = '/swagger'
    SWAGGER_LOGIN_PATH = '/login'

    def __init__(
            self,
            *,
            swagger_title_prefix: str,
            routers: Dict[int, List[CustomRouter]],
            application_id: int,
            mount_path: str,
            middleware: Optional[List[Middleware]] = None,
    ):
        """
        :param swagger_title_prefix: Префикс названия приложения.
        :param routers: Словарь роутеров. Ключ - версия API, значение - список роутеров.
        :param application_id: Идентификатор приложения.
        :param mount_path: Путь монтируемого приложения.
        :param middleware: Список дополнительных middleware.
        """
        self._title = f'{swagger_title_prefix} {app_settings.SWAGGER_TITLE}'
        self._version = app_settings.APP_VERSION
        self._routers = routers
        self._middleware = list()
        self._application_id = application_id
        self._mount_path = mount_path
        self._oauth2_scheme = OAuth2PasswordBearer(
            tokenUrl=f'{app_settings.ROOT_PATH}{self._mount_path}{self.SWAGGER_ROUTER_PREFIX}{self.SWAGGER_LOGIN_PATH}',
        )
        self._middleware.append(
            Middleware(
                CORSMiddleware,
                allow_origins=['*'],
                allow_methods=['GET', 'POST', 'PUT', 'PATCH', 'DELETE', 'OPTIONS'],
                allow_headers=[
                    'X-CSRF-Token',
                    'X-Requested-With',
                    'Accept',
                    'Accept-Version',
                    'Content-Length',
                    'Content-MD5',
                    'Content-Type',
                    'Date',
                    'X-Api-Version',
                    'Authorization',
                    'api-key',
                ],
                allow_credentials=True,
                expose_headers=['*'],
                max_age=31536000,
            ),
        )
        self._middleware.append(
            Middleware(
                SessionMiddleware,
                application_id=self._application_id,
            ),
        )
        if middleware:
            self._middleware.extend(middleware)
        self._swagger_authentication_router = CustomRouter(
            router_prefix=self.SWAGGER_ROUTER_PREFIX,
            name='Swagger',
            description='Авторизация для Swagger',
            has_authentication=False,
            include_in_schema=False,
        )

        @self._swagger_authentication_router.api_router.post(
            path=self.SWAGGER_LOGIN_PATH,
            summary='Авторизация Swagger',
            response_model=Dict[str, str],
            status_code=status.HTTP_200_OK,
            responses={
                status.HTTP_200_OK: {
                    'access_token': 'eyJhbGciOiJIUz.eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZS.SflKxwRJSMeKKF2QT4fwp',
                    'token_type': 'bearer',
                },
            },
        )
        async def login(
                form_data: OAuth2PasswordRequestForm = Depends(),
                auth_controller: AuthController = Depends(self._authentication_controller),
        ) -> Dict[str, str]:
            return await auth_controller.login_by_userpass_in_swagger(
                form_data=form_data,
                app_mount_path=self._mount_path,
            )

    @property
    def title(self) -> str:
        """Возвращает название приложения.

        :return: Название приложения.
        """
        return self._title

    @property
    def mount_path(self) -> str:
        """Возвращает монтируемый путь.

        :return: Монтируемый путь.
        """
        return self._mount_path

    @classmethod
    async def _authentication_controller(cls, _: Request) -> AuthController:
        """Зависимость с контроллером авторизации и аутентификации.

        :param _: Внешний запрос.
        :return: Контроллер аутентификации.
        """
        return AuthController(authentication_repository=AuthRepository(auth_url=app_settings.AUTH_URL))

    def create_app(self) -> FastAPI:
        """Создание экземпляра монтируемого приложения.

        :return: Экземпляр монтируемого приложения.
        """
        openapi_tags = list()
        for routers in self._routers.values():
            for router in routers:
                openapi_tags.append(
                    {
                        'name': router.name,
                        'description': router.description,
                    },
                )
        application = FastAPI(
            title=self._title,
            openapi_tags=openapi_tags,
            version=self._version,
            middleware=self._middleware,
            redirect_slashes=False,
            docs_url='/docs',
        )

        @application.exception_handler(BaseResponseError)
        async def handle_base_response_error(_: Request, exception: BaseResponseError) -> JSONResponse:
            """Обработка ошибок без данных.

            :param _: Запрос.
            :param exception: Объект исключения без данных.
            :return: Ответ с сообщением об ошибке.
            """
            message = exception.message
            if hasattr(message, 'value'):
                message = str(message.value)
            return await JsonResponseMapper.get_from_base_response_error(
                exception=exception,
                message=str(message),
            )

        @application.exception_handler(PydanticValidationError)
        async def handle_validation_error(_: Request, exception: PydanticValidationError) -> JSONResponse:
            """Обработка ошибок валидации Pydantic.

            :param _: Внешний запрос.
            :param exception: Объект исключения валидации Pydantic.
            :return: Ответ с сообщением об ошибке.
            """
            return await JsonResponseMapper.get_from_pydantic_validation_error(
                pydantic_validation_error=exception,
            )

        @application.exception_handler(Exception)
        async def handle_exception(_: Request, exception: Exception) -> JSONResponse:
            """Обработка внештатных исключений.

            :param _: Запрос.
            :param exception: Объект исключения.
            :return: Ответ с сообщением об ошибке.
            """
            if isinstance(exception, (StarletteHTTPException, RequestValidationError)):
                raise exception
            return await JsonResponseMapper.get_from_exception(exception=exception)

        async def _get_session(
                _: Request,
                access_token: str = Depends(self._oauth2_scheme),
                auth_controller: AuthController = Depends(self._authentication_controller),
        ) -> None:
            """Зависимость с аутентификацией пользователя при обработке внешних запросов.

            :param _: Внешний запрос.
            :param access_token: Токен доступа.
            :param auth_controller: Контроллер авторизации и аутентификации.
            :return: None.
            """
            access_token_response = await auth_controller.verify_access_token(
                access_token=access_token,
                app_mount_path=self._mount_path,
            )
            SessionManager.update_user_id(user_id=access_token_response.session.user_id)

        for api_version, routers in self._routers.items():
            if api_version < 0:
                raise ValueError(f'Invalid api version: {api_version}')
            for router in routers:
                prefix = f'/v{api_version}' if api_version > 0 else ''
                if router.has_authentication:
                    application.include_router(
                        router.api_router,
                        prefix=prefix,
                        tags=[router.name],
                        dependencies=[Depends(_get_session)],
                    )
                else:
                    application.include_router(router.api_router, prefix=prefix, tags=[router.name])
        application.include_router(
            self._swagger_authentication_router.api_router,
            tags=[self._swagger_authentication_router.name],
        )
        return application
