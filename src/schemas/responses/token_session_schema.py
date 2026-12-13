from pydantic import Field

from src.schemas.common import BaseSchema


class TokenSessionSchema(BaseSchema):
    """Сессия пользователя в ответе проверки токена."""

    user_id: int = Field(
        description='ID пользователя',
        ge=1,
        examples=[1],
    )
