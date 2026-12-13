from enum import Enum


class ApplicationEnum(int, Enum):
    """Перечисление приложений."""

    web = 1
    admin = 2
