from enum import Enum


class StaticFileNameEnum(str, Enum):
    """Перечисление названий файлов в памяти."""

    SUCCESS_LOGIN_TEMPLATE = 'success_login_template.html'
