from http import HTTPStatus
from typing import Any

from src.enums import MessageEnum

from .base_response_error import BaseResponseError


class ValidationError(BaseResponseError):
    """Ошибка валидации."""

    def __init__(self, data: Any):
        super().__init__(
            message=MessageEnum.VALIDATION_ERROR_MESSAGE,
            code=HTTPStatus.UNPROCESSABLE_ENTITY,
        )
        self._data = data

    @property
    def data(self) -> Any:
        return self._data
