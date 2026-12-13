from datetime import datetime
from datetime import timedelta

from settings import app_settings
from src.schemas.data_transfer_objects import AccessTokenFullDto
from src.schemas.data_transfer_objects import RefreshTokenFullDto


class AccessTokenDtoMapper:
    """Сборка DTO access-токенов."""

    @staticmethod
    def map_from_refresh_token(user_id: int, refresh_token_dto: RefreshTokenFullDto) -> AccessTokenFullDto:
        """Сборка access-токена, используя refresh-токен.

        :param user_id: ID пользователя.
        :param refresh_token_dto: DTO refresh-токена.
        :return: DTO access-токена.
        """
        created_at = datetime.now().replace(microsecond=0)
        refresh_id = refresh_token_dto.id
        if refresh_id is None:
            raise ValueError('refresh_token_dto.id is required')
        return AccessTokenFullDto(
            user_id=user_id,
            expire_at=created_at + timedelta(minutes=app_settings.ACCESS_TOKEN_EXPIRES_MINUTES),
            created_at=created_at,
            refresh_id=refresh_id,
        )
