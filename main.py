from fastapi import FastAPI
from uvicorn import run

from settings import app_settings
from src.application import MountedApplication
from src.application import RootApplication
from src.builtin_types import CustomLogger
from src.enums import ApplicationEnum
from src.routers import admin_user_router
from src.routers import web_authentication_router
from src.routers import web_authorization_router
from src.routers import web_post_router

app = FastAPI()

web_application = MountedApplication(
    swagger_title_prefix='Web',
    routers={
        0: [],
        1: [
            web_post_router,
            web_authorization_router,
            web_authentication_router,
        ],
        2: [],
    },
    application_id=ApplicationEnum.web.value,
    mount_path='/web',
)
admin_application = MountedApplication(
    swagger_title_prefix='Admin',
    routers={
        0: [],
        1: [
            admin_user_router,
        ],
        2: [],
    },
    application_id=ApplicationEnum.admin.value,
    mount_path='/admin',
)
main_application = RootApplication(
    mounted_applications=[
        admin_application,
        web_application,
    ],
)
application = main_application.create_app()
app = application


def main():
    """Запуск тестового сервера."""
    try:
        CustomLogger.info('Start FastAPI application')
        run(
            application,
            host=app_settings.HOST,
            port=app_settings.PORT,
            log_config=CustomLogger.LOGGING_CONFIG,
        )
    except Exception as e:
        CustomLogger.error(f'FastAPI start failed: {e}')


if __name__ == '__main__':
    main()
