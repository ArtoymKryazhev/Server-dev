from contextvars import ContextVar
from uuid import uuid4


class Session:
    """Сессия внешнего запроса."""

    def __init__(
            self,
            request_id: str,
            application_id: int,
            user_id: int,
    ):
        self._request_id = request_id
        self._application_id = application_id
        self._user_id = user_id

    @property
    def request_id(self) -> str:
        return self._request_id

    @property
    def application_id(self) -> int:
        return self._application_id

    @application_id.setter
    def application_id(self, application_id: int) -> None:
        if application_id <= 0:
            raise ValueError(f'application_id must be positive integer, got {application_id}')
        self._application_id = application_id

    @property
    def user_id(self) -> int:
        return self._user_id

    @user_id.setter
    def user_id(self, user_id: int) -> None:
        if user_id <= 0:
            raise ValueError(f'user_id must be positive integer, got {user_id}')
        self._user_id = user_id

    def __repr__(self) -> str:
        return f'{self.__class__.__name__}({self.request_id}, {self.user_id})'


external_request_session: ContextVar[Session] = ContextVar(
    'external_request_session',
    default=Session(request_id=str(uuid4()), application_id=0, user_id=0),
)
