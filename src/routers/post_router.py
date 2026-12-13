from datetime import date
from typing import Annotated
from typing import List
from typing import Optional

from fastapi import Depends
from fastapi import HTTPException
from fastapi import Path
from fastapi import Query
from fastapi import status

from src.controllers import PostController
from src.dependencies import get_post_controller
from src.schemas.data_transfer_objects import PostFullDto

from .custom_router import CustomRouter

web_post_router = CustomRouter(
    router_prefix='/post',
    name='Посты',
    description='Методы для работы с постами',
    deprecated=False,
    has_authentication=True,
)


@web_post_router.api_router.get(
    '/many',
    summary='Список постов',
    response_model=List[PostFullDto],
    status_code=status.HTTP_200_OK,
)
async def get_post_many(
        post_controller: Annotated[PostController, Depends(get_post_controller)],
) -> List[PostFullDto]:
    """Получение списка постов."""
    return await post_controller.get_post_many()


@web_post_router.api_router.get(
    '/user/{user_id}',
    summary='Посты пользователя',
    response_model=List[PostFullDto],
    status_code=status.HTTP_200_OK,
)
async def get_posts_by_user_id(
        post_controller: Annotated[PostController, Depends(get_post_controller)],
        user_id: int = Path(description='ID пользователя', ge=1, examples=[1]),
        limit: int = Query(default=20, ge=1, le=100, description='Размер страницы'),
        offset: int = Query(default=0, ge=0, description='Смещение'),
        created_at: Optional[date] = Query(
            default=None,
            alias='createdAt',
            description='Дата создания',
        ),
) -> List[PostFullDto]:
    """Отбор постов по ID пользователя с пагинацией и датой создания."""
    return await post_controller.get_posts_by_user_id(
        user_id=user_id,
        limit=limit,
        offset=offset,
        created_at=created_at,
    )


@web_post_router.api_router.get(
    '/{post_id}',
    summary='Пост по идентификатору',
    response_model=PostFullDto,
    status_code=status.HTTP_200_OK,
)
async def get_post_by_id(
        post_controller: Annotated[PostController, Depends(get_post_controller)],
        post_id: int = Path(description='ID поста', ge=1, examples=[1]),
) -> PostFullDto:
    """Получение информации о посте."""
    post = await post_controller.get_post_by_id(post_id=post_id)
    if post is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Пост не найден')
    return post


@web_post_router.api_router.post(
    '',
    summary='Создание поста',
    response_model=PostFullDto,
    status_code=status.HTTP_201_CREATED,
)
async def create_post(
        post: PostFullDto,
        post_controller: Annotated[PostController, Depends(get_post_controller)],
) -> PostFullDto:
    """Создание поста."""
    return await post_controller.create_post(post=post)


@web_post_router.api_router.put(
    '/{post_id}',
    summary='Редактирование поста',
    response_model=PostFullDto,
    status_code=status.HTTP_200_OK,
)
async def update_post(
        post: PostFullDto,
        post_controller: Annotated[PostController, Depends(get_post_controller)],
        post_id: int = Path(description='ID поста', ge=1, examples=[1]),
) -> PostFullDto:
    """Редактирование поста."""
    updated = await post_controller.update_post(post_id=post_id, post=post)
    if updated is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Пост не найден')
    return updated


@web_post_router.api_router.delete(
    '/{post_id}',
    summary='Удаление поста',
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_post(
        post_controller: Annotated[PostController, Depends(get_post_controller)],
        post_id: int = Path(description='ID поста', ge=1, examples=[1]),
) -> None:
    """Удаление поста."""
    deleted = await post_controller.delete_post(post_id=post_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Пост не найден')
