from typing import List
from typing import Optional

from fastapi import HTTPException
from fastapi import status
from passlib.context import CryptContext

from src.builtin_types import CustomLogger
from src.interfaces.controllers import BaseControllerInterface
from src.repositories import UserRepository
from src.schemas.data_transfer_objects import UserFullDto


class UserController(BaseControllerInterface):
    """Контроллер для работы с пользователями."""

    def __init__(self, user_repository: UserRepository, password_context: CryptContext):
        self._user_repository = user_repository
        self._password_context = password_context

    async def _with_hashed_password(self, user_full_dto: UserFullDto) -> UserFullDto:
        if user_full_dto.id is not None:
            existing = await self._user_repository.get_one_full_by_id(object_id=user_full_dto.id)
            if existing is not None and user_full_dto.password == existing.password:
                return user_full_dto
        return user_full_dto.model_copy(
            update={'password': self._password_context.hash(user_full_dto.password)},
        )

    async def get_user_by_id(self, user_id: int) -> Optional[UserFullDto]:
        """Получение пользователя по ID.

        :param user_id: ID пользователя.
        :return: Полный DTO пользователя.
        """
        return await self._user_repository.get_one_full_by_id(object_id=user_id)

    async def get_user_many(self) -> List[UserFullDto]:
        """Получение списка пользователей.

        :return: Список пользователей.
        """
        return await self._user_repository.get_many_full()

    async def create_user(self, user: UserFullDto) -> UserFullDto:
        """Создание пользователя.

        :param user: Данные пользователя.
        :return: Созданный пользователь.
        """
        hashed = user.model_copy(update={'password': self._password_context.hash(user.password)})
        return await self._user_repository.upsert(dto=hashed)

    async def update_user(self, user_id: int, user: UserFullDto) -> Optional[UserFullDto]:
        """Редактирование пользователя.

        :param user_id: ID пользователя.
        :param user: Новые данные пользователя.
        :return: Обновлённый пользователь.
        """
        existing = await self._user_repository.get_one_full_by_id(object_id=user_id)
        if existing is None:
            return None
        password = user.password
        if password != existing.password:
            password = self._password_context.hash(password)
        return await self._user_repository.upsert(
            dto=user.model_copy(update={'id': user_id, 'password': password}),
        )

    async def delete_user(self, user_id: int) -> bool:
        """Удаление пользователя.

        :param user_id: ID пользователя.
        :return: Признак удаления.
        """
        return await self._user_repository.delete_one_by_id(object_id=user_id)

    async def upsert(self, user_full_dto: UserFullDto) -> UserFullDto:
        """Создание или обновление пользователя.

        :param user_full_dto: Данные пользователя.
        :return: Сохранённый пользователь.
        """
        CustomLogger.info('Upsert user')
        return await self._user_repository.upsert(dto=await self._with_hashed_password(user_full_dto))

    async def upsert_many(self, user_dto_list: List[UserFullDto]) -> List[UserFullDto]:
        """Создание или обновление списка пользователей.

        :param user_dto_list: Список пользователей.
        :return: Сохранённые пользователи.
        """
        CustomLogger.info('Upsert user list')
        result: List[UserFullDto] = []
        for user_full_dto in user_dto_list:
            result.append(await self.upsert(user_full_dto=user_full_dto))
        return result

    async def get_all(self) -> List[UserFullDto]:
        """Получение списка пользователей.

        :return: Список пользователей.
        """
        return await self._user_repository.get_many_full()

    async def get_one(self, user_id: int) -> UserFullDto:
        """Получение пользователя.

        :param user_id: ID пользователя.
        :return: Пользователь.
        """
        user = await self._user_repository.get_one_full_by_id(object_id=user_id)
        if user is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Пользователь не найден')
        return user

    async def delete(self, user_id: int) -> None:
        """Удаление пользователя.

        :param user_id: ID пользователя.
        :return: None.
        """
        CustomLogger.info(f'Delete user: {user_id}')
        await self._user_repository.delete_one_by_id(object_id=user_id)
