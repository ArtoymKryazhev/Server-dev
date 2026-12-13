from src.schemas.requests import LoginRequestSchema


class LoginRequestMapper:
    """Сборка запроса для входа в систему."""

    @staticmethod
    async def map_login_request(login: str, password: str) -> LoginRequestSchema:
        """Сборка схемы запроса для входа в систему.

        :param login: Логин пользователя.
        :param password: Пароль пользователя.
        :return: Запрос для входа в систему.
        """
        return LoginRequestSchema(login=login, password=password)
