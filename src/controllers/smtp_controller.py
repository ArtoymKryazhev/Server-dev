from src.builtin_types import CustomLogger
from src.enums import StaticFileNameEnum
from src.interfaces.controllers import BaseControllerInterface
from src.repositories import SMTPRepository
from src.repositories import StaticFilesRepository
from src.utils import CommonUtils


class SMTPController(BaseControllerInterface):
    """Контроллер для работы с SMTP."""

    def __init__(self, smtp_repository: SMTPRepository, static_files_repository: StaticFilesRepository) -> None:
        self._smtp_repository = smtp_repository
        self._static_files_repository = static_files_repository

    async def send_login_message(self, email_to: str, username: str) -> None:
        """Отправка сообщений об успешном входе в приложение.

        :param email_to: Почта адресата.
        :param username: Имя пользователя.
        :return: None.
        """
        CustomLogger.info(f'Send login email to: {email_to}')
        await self._smtp_repository.send_message(
            email_message=CommonUtils.get_login_email_message(
                email_to=email_to,
                username=username,
                email_message_content=await self._static_files_repository.get_file_as_bytes(
                    file_name=StaticFileNameEnum.SUCCESS_LOGIN_TEMPLATE.value,
                ),
            ),
        )
