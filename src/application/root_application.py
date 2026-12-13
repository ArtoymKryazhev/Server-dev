from contextlib import asynccontextmanager
from typing import AsyncGenerator
from typing import List
from urllib.parse import urlparse

from fastapi import FastAPI
from fastapi.routing import Mount
from ping3 import ping

from settings import app_settings
from src.builtin_types import CustomLogger

from .mounted_application import MountedApplication


class RootApplication:
    """Корневое FastAPI приложение."""

    def __init__(
            self,
            *,
            mounted_applications: List[MountedApplication],
    ):
        """
        :param mounted_applications: Монтируемые приложения.
        """
        self._mounted_applications = mounted_applications

    @classmethod
    def _ping_host(cls, full_url: str) -> bool:
        """Проверка доступности хоста.

        :param full_url: Полный адрес хоста.
        :return: Результат пинга.
        """
        CustomLogger.info(message=f'Ping host: {full_url}')
        host = urlparse(full_url).hostname
        result = ping(host)
        if isinstance(result, float):
            return True
        return False

    @asynccontextmanager
    async def _lifespan(self, application: FastAPI) -> AsyncGenerator[None, None]:
        """Жизненный цикл приложения.

        :param application: Экземпляр приложения.
        :return: None.
        """
        CustomLogger.init(is_debug=app_settings.IS_DEBUG)
        CustomLogger.info('Start root application')
        for route in application.routes:
            if isinstance(route, Mount):
                CustomLogger.info(f'Mounted application: {route.name} {route.path}')
        yield
        CustomLogger.info('Stop root application')

    def create_app(self) -> FastAPI:
        """Создание экземпляра корневого приложения.

        :return: Экземпляр корневого приложения.
        """
        application = FastAPI(
            title=app_settings.SWAGGER_TITLE,
            version=app_settings.APP_VERSION,
            root_path=app_settings.ROOT_PATH,
            lifespan=self._lifespan,
            redirect_slashes=False,
        )
        for mounted_application in self._mounted_applications:
            mounted_fast_api_instance = mounted_application.create_app()
            application.mount(
                path=mounted_application.mount_path,
                app=mounted_fast_api_instance,
                name=mounted_application.title,
            )
        return application
