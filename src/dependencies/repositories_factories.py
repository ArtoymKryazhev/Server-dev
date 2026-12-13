from aiosmtplib import SMTP

from settings import app_settings
from src.repositories import SMTPRepository
from src.repositories import StaticFilesRepository


def smtp_repository_factory(smtp_session: SMTP) -> SMTPRepository:
    """Фабрика репозиториев SMTP.

    :param smtp_session: Сессия SMTP.
    :return: Репозиторий SMTP.
    """
    return SMTPRepository(smtp_session=smtp_session, is_need_send_email=app_settings.IS_NEED_SEND_EMAIL)


def static_files_repository_factory(static_path: str = app_settings.STATIC_PATH) -> StaticFilesRepository:
    """Фабрика репозиториев для работы со статичными файлами.

    :return: Репозиторий для работы со статичными файлами.
    """
    return StaticFilesRepository(static_path=static_path)
