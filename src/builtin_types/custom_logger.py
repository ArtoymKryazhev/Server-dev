from logging import DEBUG
from logging import Logger
from logging import getLogger
from logging.config import dictConfig
from typing import Optional

from .session import Session


class CustomLogger:
    """Логгер."""

    LOGGING_CONFIG = {
        'version': 1,
        'disable_existing_loggers': True,
        'formatters': {
            'standard': {
                'format': '%(asctime)s [%(levelname)s] %(name)s: %(message)s',
            },
        },
        'handlers': {
            'default': {
                'class': 'logging.StreamHandler',
                'formatter': 'standard',
            },
        },
        'loggers': {
            'uvicorn.error': {
                'level': 'INFO',
                'handlers': [
                    'default',
                ],
            },
            'uvicorn.access': {
                'handlers': [
                    'default',
                ],
                'level': 'INFO',
                'propagate': False,
            },
            'app': {
                'handlers': [
                    'default',
                ],
                'level': 'INFO',
                'propagate': True,
            },
        },
    }

    app_logger: Optional[Logger] = None

    @classmethod
    def init(cls, is_debug: bool = False) -> None:
        """Инициализация логгера.

        :param is_debug: Режим отладки.
        :return: None.
        """
        dictConfig(cls.LOGGING_CONFIG)
        cls.app_logger = getLogger('app')
        if is_debug:
            cls.app_logger.setLevel(DEBUG)
        getLogger('sqlalchemy.engine.Engine').disabled = not is_debug

    @classmethod
    def _get_session_log(cls, session: Session, message: str) -> str:
        """Сборка сообщения для сессионных логов.

        :param session: Сессия внешнего запроса.
        :param message: Сообщение.
        :return: Сообщение для сессии.
        """
        return (
            f'User: {session.user_id} | Request: {session.request_id} | '
            f'App: {session.application_id} | {message}'
        )

    @classmethod
    def debug(cls, message: str) -> None:
        """Логирование отладочных сообщений.

        :param message: Сообщение.
        :return: None.
        """
        from src.builtin_types import external_request_session

        if cls.app_logger:
            session = external_request_session.get()
            if not session:
                cls.app_logger.debug(message)
            else:
                cls.app_logger.debug(cls._get_session_log(session=session, message=message))

    @classmethod
    def info(cls, message: str) -> None:
        """Логирование информационных сообщений.

        :param message: Сообщение.
        :return: None.
        """
        from src.builtin_types import external_request_session

        if cls.app_logger:
            session = external_request_session.get()
            if not session:
                cls.app_logger.info(message)
            else:
                cls.app_logger.info(cls._get_session_log(session=session, message=message))

    @classmethod
    def warning(cls, message: str) -> None:
        """Логирование предупреждений.

        :param message: Сообщение.
        :return: None.
        """
        from src.builtin_types import external_request_session

        if cls.app_logger:
            session = external_request_session.get()
            if not session:
                cls.app_logger.warning(message)
            else:
                cls.app_logger.warning(cls._get_session_log(session=session, message=message))

    @classmethod
    def error(cls, message: str) -> None:
        """Логирование ошибок.

        :param message: Сообщение.
        :return: None.
        """
        from src.builtin_types import external_request_session

        if cls.app_logger:
            session = external_request_session.get()
            if not session:
                cls.app_logger.error(message)
            else:
                cls.app_logger.error(cls._get_session_log(session=session, message=message))
