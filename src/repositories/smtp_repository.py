from email.message import EmailMessage
from typing import Any
from typing import Callable
from typing import Coroutine

from aiosmtplib import SMTP
from aiosmtplib import SMTPException

from src.builtin_types import CustomLogger
from src.interfaces.repositories import BaseRepositoryInterface


def smtp_exception_handler(
        method: Callable[..., Coroutine[Any, Any, Any]],
) -> Callable[..., Coroutine[Any, Any, Any]]:
    """Декоратор для обработки SMTP ошибок.

    :param method: Декорируемый метод.
    :return: Декорированный метод.
    """

    async def wrapper(*args, **kwargs) -> Any:
        try:
            return await method(*args, **kwargs)
        except SMTPException as exc:
            CustomLogger.error(f'SMTP unexpected error: {exc}')
            raise exc

    return wrapper


class SMTPRepository(BaseRepositoryInterface):
    """Репозиторий для работы с SMTP."""

    def __init__(self, smtp_session: SMTP, is_need_send_email: bool) -> None:
        self._smtp_session = smtp_session
        self._is_need_send_email = is_need_send_email

    @smtp_exception_handler
    async def send_message(self, email_message: EmailMessage) -> None:
        """Отправка сообщения на почту.

        :param email_message: Сообщения для пользователя
        :return: None.
        """
        if self._is_need_send_email:
            CustomLogger.debug(f'Send email to: {email_message["To"]}')
            await self._smtp_session.send_message(email_message)
