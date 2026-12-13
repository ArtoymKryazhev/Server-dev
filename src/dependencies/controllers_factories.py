from src.controllers import SMTPController
from src.repositories import SMTPRepository
from src.repositories import StaticFilesRepository


def smtp_controller_factory(
        smtp_repository: SMTPRepository,
        static_files_repository: StaticFilesRepository,
) -> SMTPController:
    """Фабрика контроллеров для работы с SMTP.

    :param smtp_repository: Репозиторий для работы с SMTP.
    :param static_files_repository: Репозиторий для работы со статическими файлами.
    :return: Контроллер для работы с SMTP.
    """
    return SMTPController(smtp_repository=smtp_repository, static_files_repository=static_files_repository)
