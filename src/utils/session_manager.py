from src.builtin_types import external_request_session


class SessionManager:
    """Обновление сессии внешнего запроса."""

    @staticmethod
    def update_user_id(user_id: int) -> None:
        """Запись идентификатора пользователя в текущую сессию.

        :param user_id: ID пользователя.
        :return: None.
        """
        session = external_request_session.get()
        session.user_id = user_id
