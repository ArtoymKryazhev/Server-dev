from http import HTTPStatus
from typing import Any

from fastapi.responses import JSONResponse
from pydantic import ValidationError as PydanticValidationError

from src.exceptions import BaseResponseError
from src.exceptions import ValidationError


class JsonResponseMapper:
    """Сборка JSON-ответов для обработчиков ошибок."""

    @staticmethod
    async def get_from_base_response_error(
            exception: BaseResponseError,
            message: str,
    ) -> JSONResponse:
        """Ответ для прикладной ошибки.

        :param exception: Исключение ответа.
        :param message: Текст ошибки.
        :return: JSON-ответ.
        """
        content: dict[str, Any] = {'detail': message}
        if isinstance(exception, ValidationError):
            content['data'] = exception.data
        return JSONResponse(status_code=exception.code, content=content)

    @staticmethod
    async def get_from_pydantic_validation_error(
            pydantic_validation_error: PydanticValidationError,
    ) -> JSONResponse:
        """Ответ для ошибки валидации Pydantic.

        :param pydantic_validation_error: Исключение валидации.
        :return: JSON-ответ.
        """
        return JSONResponse(
            status_code=HTTPStatus.UNPROCESSABLE_ENTITY,
            content={'detail': pydantic_validation_error.errors()},
        )

    @staticmethod
    async def get_from_exception(exception: Exception) -> JSONResponse:
        """Ответ для внештатного исключения.

        :param exception: Исключение.
        :return: JSON-ответ.
        """
        return JSONResponse(
            status_code=HTTPStatus.INTERNAL_SERVER_ERROR,
            content={'detail': str(exception)},
        )
