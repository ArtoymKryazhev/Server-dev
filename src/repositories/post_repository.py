from datetime import date
from typing import List
from typing import Optional

from sqlalchemy import func
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.models import PostModel
from src.schemas.data_transfer_objects import PostFullDto

from .base_db_repository import BaseDbRepository


class PostRepository(BaseDbRepository[PostModel, PostFullDto, PostFullDto]):
    """Репозиторий для работы с постами."""

    def __init__(self, async_db_session: AsyncSession):
        super().__init__(
            async_db_session=async_db_session,
            model_type=PostModel,
            full_schema_type=PostFullDto,
            short_schema_type=PostFullDto,
        )

    async def get_posts_by_user_id(
            self,
            user_id: int,
            limit: int,
            offset: int,
            created_at: Optional[date] = None,
    ) -> List[PostFullDto]:
        """Отбор постов пользователя с пагинацией и датой создания.

        :param user_id: ID пользователя.
        :param limit: Количество записей.
        :param offset: Смещение.
        :param created_at: Дата создания.
        :return: Список постов.
        """
        statement = select(self._model_type).where(self._model_type.user_id == user_id)
        if created_at is not None:
            statement = statement.where(func.date(self._model_type.created_at) == created_at)
        statement = statement.offset(offset).limit(limit)
        result = await self._async_db_session.execute(statement)
        models = result.scalars().all()
        return [self._full_schema_type.model_validate(obj=model) for model in models]
