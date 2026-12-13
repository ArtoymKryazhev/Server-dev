from aiohttp import ClientResponse

from src.schemas.responses import TokenSessionSchema
from src.schemas.responses import VerifyAccessTokenResponse


class VerifyAccessTokenResponseMapper:
    """Сборка ответа на проверку access-токена."""

    @staticmethod
    def map_verify_access_token_response(
            access_token: str,
            user_id: int,
    ) -> VerifyAccessTokenResponse:
        """Сборка схемы ответа на проверку access-токена.

        :param access_token: access-токен.
        :param user_id: ID пользователя.
        :return: Ответ на проверку access-токена.
        """
        return VerifyAccessTokenResponse(
            access_token=access_token,
            session=TokenSessionSchema(user_id=user_id),
        )

    @staticmethod
    async def map_from_http_response(response: ClientResponse) -> VerifyAccessTokenResponse:
        """Сборка ответа на проверку access-токена из HTTP-ответа.

        :param response: HTTP-ответ.
        :return: Ответ на проверку access-токена.
        """
        data = await response.json()
        return VerifyAccessTokenResponse.model_validate(data)
