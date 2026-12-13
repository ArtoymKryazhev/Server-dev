from typing import Annotated
from typing import List

from fastapi import Depends
from fastapi import Path
from fastapi import status

from src.controllers import UserController
from src.dependencies import get_user_controller
from src.schemas.data_transfer_objects import UserFullDto

from .custom_router import CustomRouter

admin_user_router = CustomRouter(
    router_prefix='/user',
    name='Пользователя',
    description='Методы для работы с пользователями в админ-панели',
    deprecated=False,
    has_authentication=False,
)


@admin_user_router.api_router.put(
    path='',
    description='Создание/обновления пользователя',
    summary='Создание/обновление пользователя',
    response_model=UserFullDto,
    status_code=status.HTTP_201_CREATED,
)
async def upsert(
        user_dto: UserFullDto,
        user_controller: Annotated[UserController, Depends(get_user_controller)],
) -> UserFullDto:
    """Создание/обновления пользователя."""
    return await user_controller.upsert(user_full_dto=user_dto)


@admin_user_router.api_router.put(
    path='/many',
    description='Создание/обновления списка пользователей',
    summary='Создание/обновления списка пользователей',
    response_model=List[UserFullDto],
    status_code=status.HTTP_201_CREATED,
)
async def upsert_many(
        user_dto_list: List[UserFullDto],
        user_controller: Annotated[UserController, Depends(get_user_controller)],
) -> List[UserFullDto]:
    """Создание/обновления списка пользователей."""
    return await user_controller.upsert_many(user_dto_list=user_dto_list)


@admin_user_router.api_router.get(
    path='/many',
    description='Получение списка пользователей',
    summary='Получение списка пользователей',
    response_model=List[UserFullDto],
    status_code=status.HTTP_200_OK,
)
async def get_many(
        user_controller: Annotated[UserController, Depends(get_user_controller)],
) -> List[UserFullDto]:
    """Получение списка пользователей."""
    return await user_controller.get_all()


@admin_user_router.api_router.get(
    path='/{userId}',
    description='Получение пользователя',
    summary='Получение пользователя',
    response_model=UserFullDto,
    status_code=status.HTTP_200_OK,
)
async def get_one(
        user_controller: Annotated[UserController, Depends(get_user_controller)],
        user_id: int = Path(
            description='ID пользователя',
            alias='userId',
            ge=1,
            examples=[1],
        ),
) -> UserFullDto:
    """Получение пользователя."""
    return await user_controller.get_one(user_id=user_id)


@admin_user_router.api_router.delete(
    path='/{userId}',
    description='Удаление пользователя',
    summary='Удаление пользователя',
    response_model=None,
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_one(
        user_controller: Annotated[UserController, Depends(get_user_controller)],
        user_id: int = Path(
            description='ID пользователя',
            alias='userId',
            ge=1,
            examples=[1],
        ),
) -> None:
    """Удаление пользователя."""
    return await user_controller.delete(user_id=user_id)
