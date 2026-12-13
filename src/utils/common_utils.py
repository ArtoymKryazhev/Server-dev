from email.message import EmailMessage
from typing import Optional
from typing import Union
from urllib.parse import ParseResult
from urllib.parse import urljoin
from urllib.parse import urlparse
from urllib.parse import urlunparse

from jose import jwt
from jose.exceptions import ExpiredSignatureError
from jose.exceptions import JWTError
from passlib.context import CryptContext

from settings import app_settings
from src.enums import EmailSubjectEnum
from src.enums import EncodingEnum
from src.exceptions import ExpiredJwtTokenError
from src.exceptions import InvalidTokenError
from src.schemas.data_transfer_objects import AccessTokenFullDto
from src.schemas.data_transfer_objects import RefreshTokenFullDto
from src.schemas.data_transfer_objects import TokenDto

from .token_dto_mapper import TokenDtoMapper


class CommonUtils:
    """Базовые утилиты."""

    @staticmethod
    def create_jwt_token(token_dto: Union[AccessTokenFullDto, RefreshTokenFullDto]) -> str:
        """Создание JWT токена.

        :param token_dto: Сущность токена.
        :return: Токен.
        """
        token_dict = {
            'user': str(token_dto.user_id),
            'aud': str(token_dto.application_id),
            'exp': token_dto.expire_at.timestamp(),
            'iat': token_dto.created_at.timestamp(),
            'jti': str(token_dto.id),
        }
        return str(jwt.encode(token_dict, app_settings.SECRET_KEY, algorithm=app_settings.JWT_ALGORITHM))

    @staticmethod
    def decode_jwt_token(token: str) -> TokenDto:
        """Декодирование JWT токена.

        :param token: Токен.
        :return: Данные токена.
        :raise ExpiredJwtTokenError: Если срок действия токена истек.
        :raise InvalidTokenError: Если токен невалидный.
        """
        try:
            decoded_dict = jwt.decode(
                token=token,
                key=app_settings.SECRET_KEY,
                algorithms=[
                    app_settings.JWT_ALGORITHM,
                ],
                options={'verify_aud': False},
            )
        except ExpiredSignatureError:
            raise ExpiredJwtTokenError()
        except JWTError:
            raise InvalidTokenError()
        except Exception:
            raise
        return TokenDtoMapper.get_from_decoded_dict(decoded_dict=decoded_dict)

    @staticmethod
    def verify_password(plain_password: str, hashed_password: str, password_context: CryptContext) -> bool:
        """Проверка пароля.

        :param plain_password: Незашифрованный пароль.
        :param hashed_password: Зашифрованный пароль.
        :param password_context: Контекст хэширования.
        :return: Результат проверки пароля.
        """
        return bool(password_context.verify(plain_password, hashed_password))

    @staticmethod
    def check_trail_slash(path: str) -> str:
        """Проверка пути на закрывающий слэш.

        :param path: Путь.
        :return: Путь.
        """
        if not path.endswith('/'):
            path += '/'
        return path

    @classmethod
    def get_base_url(cls, url: str, mount_path: Optional[str] = None) -> str:
        """Получение корневого URL.

        :param url: URL.
        :param mount_path: Наименование монтируемого приложения.
        :return: Корневой URL.
        """
        parsed_base_url: ParseResult = urlparse(url=url)
        path = parsed_base_url.path
        if mount_path:
            path = urljoin(base=cls.check_trail_slash(parsed_base_url.path), url=f'.{mount_path}')
        result_base_url: str = urlunparse(
            (
                parsed_base_url.scheme,
                parsed_base_url.netloc,
                cls.check_trail_slash(path=path),
                parsed_base_url.params,
                parsed_base_url.query,
                parsed_base_url.fragment,
            ),
        )
        return result_base_url

    @staticmethod
    def build_email_message(
            email_to: str,
            email_message_content_string: str,
            subject: EmailSubjectEnum,
    ) -> EmailMessage:
        """Сборка сообщения для отправки на почту.

        :param email_to: Почта пользователя.
        :param email_message_content_string: Шаблон сообщения.
        :param subject: Предмет сообщения.
        :return: Сообщение для отправки на почту.
        """
        email_message = EmailMessage()
        email_message['From'] = app_settings.SMTP_USER
        email_message['To'] = email_to
        email_message['Subject'] = subject.value
        email_message.set_content(email_message_content_string, subtype='html')
        return email_message

    @classmethod
    def get_login_email_message(
            cls,
            email_to: str,
            username: str,
            email_message_content: bytes,
    ) -> EmailMessage:
        """Генерация сообщения об успешном входе для отправки на почту.

        :param email_to: Почта адресата.
        :param username: Имя пользователя.
        :param email_message_content: Содержание почтового сообщения.
        :return: Сообщение для отправки на почту.
        """
        email_message_content_string: str = email_message_content.decode(
            encoding=EncodingEnum.UTF_8.value,
        ).format(
            username=username,
        )
        return cls.build_email_message(
            email_to=email_to,
            email_message_content_string=email_message_content_string,
            subject=EmailSubjectEnum.SUCCESS_LOGIN_SUBJECT,
        )
