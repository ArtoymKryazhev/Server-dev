from functools import wraps
from typing import Any
from typing import Callable
from typing import Coroutine

from aiosmtplib import SMTPException

from settings import app_settings
from src.builtin_types import CustomLogger

from .common_factories import async_smtp_session_factory
from .controllers_factories import smtp_controller_factory
from .repositories_factories import smtp_repository_factory
from .repositories_factories import static_files_repository_factory


def add_smtp_controller(
        func: Callable[..., Coroutine[Any, Any, None]],
) -> Callable[..., Coroutine[Any, Any, None]]:
    """Декоратор для добавления контроллера SMTP.

    Параметр в функции должен иметь имя 'smtp_controller'.

    :param func: Декорируемая функция.
    :return: Декорированная функция.
    """

    @wraps(func)
    async def wrapper(*args, **kwargs) -> None:
        async_smtp_session = async_smtp_session_factory(
            hostname=app_settings.SMTP_HOST,
            port=app_settings.SMTP_PORT,
            username=app_settings.SMTP_USER,
            password=app_settings.SMTP_PASSWORD,
            timeout=app_settings.SMTP_TIMEOUT,
            use_tls=app_settings.SMTP_USE_TLS,
            start_tls=app_settings.SMTP_START_TLS,
        )
        smtp_controller = smtp_controller_factory(
            smtp_repository=smtp_repository_factory(smtp_session=async_smtp_session),
            static_files_repository=static_files_repository_factory(),
        )
        if not app_settings.IS_NEED_SEND_EMAIL:
            await func(*args, **kwargs, smtp_controller=smtp_controller)
            return
        try:
            await async_smtp_session.connect()
            await func(*args, **kwargs, smtp_controller=smtp_controller)
        except SMTPException as exc:
            CustomLogger.error(f'Exception smtp async session in {func.__name__}: {exc}')
            async_smtp_session.close()
            raise exc
        finally:
            CustomLogger.info(f'Close aiosmtplib session: {func.__name__}')
            if async_smtp_session.is_connected:
                await async_smtp_session.quit()

    return wrapper
