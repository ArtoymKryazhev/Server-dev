from src.schemas.requests import VerifyAccessTokenRequest


class VerifyAccessTokenRequestMapper:
    """Сборка запроса для проверки access-токена."""

    @staticmethod
    async def map_verify_access_token_request(access_token: str) -> VerifyAccessTokenRequest:
        """Сборка схемы запроса для проверки access-токена.

        :param access_token: Access-токен.
        :return: Запрос для проверки access-токена.
        """
        return VerifyAccessTokenRequest(access_token=access_token)
