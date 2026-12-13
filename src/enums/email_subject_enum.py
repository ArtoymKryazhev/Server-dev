from enum import Enum


class EmailSubjectEnum(str, Enum):
    """Перечисление предметов почтовых сообщений."""

    SUCCESS_LOGIN_SUBJECT = 'Успешный вход в приложение'
