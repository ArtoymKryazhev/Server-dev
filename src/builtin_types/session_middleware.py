from uuid import uuid4

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.middleware.base import RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response

from .session import Session
from .session import external_request_session


class SessionMiddleware(BaseHTTPMiddleware):
    """Промежуточное программное обеспечение для работы с сессиями."""

    def __init__(self, app, application_id: int):
        super().__init__(app)
        self._application_id = application_id

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        """Добавление сессии.

        :param request: Клиентский запрос.
        :param call_next: Функция обработки запроса.
        :return: Ответ сервера.
        """
        external_request_session.set(
            Session(
                request_id=str(uuid4()),
                application_id=self._application_id,
                user_id=0,
            ),
        )
        response = await call_next(request)
        return response
