from datetime import date
from typing import List
from typing import Optional

from src.builtin_types import external_request_session
from src.interfaces.controllers import BaseControllerInterface
from src.repositories import PostRepository
from src.schemas.data_transfer_objects import PostFullDto


class PostController(BaseControllerInterface):
    """Контроллер для работы с постами."""

    def __init__(self, post_repository: PostRepository):
        self._post_repository = post_repository

    async def get_post_by_id(self, post_id: int) -> Optional[PostFullDto]:
        """Получение поста по ID.

        :param post_id: ID поста.
        :return: Полный DTO поста.
        """
        return await self._post_repository.get_one_full_by_id(object_id=post_id)

    async def get_post_many(self) -> List[PostFullDto]:
        """Получение списка постов.

        :return: Список постов.
        """
        return await self._post_repository.get_many_full()

    async def get_posts_by_user_id(
            self,
            user_id: int,
            limit: int,
            offset: int,
            created_at: Optional[date] = None,
    ) -> List[PostFullDto]:
        """Отбор постов по ID пользователя.

        :param user_id: ID пользователя.
        :param limit: Количество записей.
        :param offset: Смещение.
        :param created_at: Дата создания.
        :return: Список постов.
        """
        return await self._post_repository.get_posts_by_user_id(
            user_id=user_id,
            limit=limit,
            offset=offset,
            created_at=created_at,
        )

    async def create_post(self, post: PostFullDto) -> PostFullDto:
        """Создание поста.

        :param post: Данные поста.
        :return: Созданный пост.
        """
        session = external_request_session.get()
        return await self._post_repository.upsert(
            dto=post.model_copy(update={'user_id': session.user_id}),
        )

    async def update_post(self, post_id: int, post: PostFullDto) -> Optional[PostFullDto]:
        """Редактирование поста.

        :param post_id: ID поста.
        :param post: Новые данные поста.
        :return: Обновлённый пост.
        """
        existing = await self._post_repository.get_one_full_by_id(object_id=post_id)
        if existing is None:
            return None
        session = external_request_session.get()
        return await self._post_repository.upsert(
            dto=post.model_copy(update={'id': post_id, 'user_id': session.user_id}),
        )

    async def delete_post(self, post_id: int) -> bool:
        """Удаление поста.

        :param post_id: ID поста.
        :return: Признак удаления.
        """
        return await self._post_repository.delete_one_by_id(object_id=post_id)
