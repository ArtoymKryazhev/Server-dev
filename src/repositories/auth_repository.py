from aiohttp import ClientSession
from aiohttp import ClientTimeout
from fastapi import status
from fastapi.security import OAuth2PasswordRequestForm

from src.builtin_types import CustomLogger
from src.enums import EncodingEnum
from src.exceptions import InvalidAccessTokenError
from src.exceptions import InvalidCredentialsError
from src.exceptions import InvalidTokenError
from src.exceptions import ValidationError
from src.interfaces.repositories import BaseRepositoryInterface
from src.schemas.responses import TokensResponse
from src.schemas.responses import VerifyAccessTokenResponse
from src.utils import CommonUtils
from src.utils import LoginRequestMapper
from src.utils import TokensResponseMapper
from src.utils import VerifyAccessTokenRequestMapper
from src.utils import VerifyAccessTokenResponseMapper


class AuthRepository(BaseRepositoryInterface):
    """Репозиторий для работы с авторизацией."""

    def __init__(self, auth_url: str):
        self._auth_url = auth_url
        self._login_by_userpass_endpoint = 'v1/authorization/login'
        self._verify_access_token_endpoint = 'v1/authentication/verify_access_token'

    async def login_by_userpass(
            self,
            form_data: OAuth2PasswordRequestForm,
            app_mount_path: str,
    ) -> TokensResponse:
        async with ClientSession(
                base_url=CommonUtils.get_base_url(url=self._auth_url, mount_path=app_mount_path),
                timeout=ClientTimeout(total=10.0),
        ) as http_client:
            CustomLogger.debug(f'Send login request: {form_data.username}')
            login_request = await LoginRequestMapper.map_login_request(
                login=form_data.username,
                password=form_data.password,
            )
            async with http_client.post(
                    url=self._login_by_userpass_endpoint,
                    json=login_request.model_dump(by_alias=True),
            ) as response:
                if response.status == status.HTTP_200_OK:
                    CustomLogger.debug(f'Login request for {form_data.username} success')
                    return await TokensResponseMapper.map_from_http_response(response=response)
                CustomLogger.error(f'Login request for {form_data.username} failed: {response.text}')
                raise InvalidCredentialsError()

    async def verify_access_token(self, access_token: str, app_mount_path: str) -> VerifyAccessTokenResponse:
        async with ClientSession(
                base_url=CommonUtils.get_base_url(url=self._auth_url, mount_path=app_mount_path),
                timeout=ClientTimeout(total=10.0),
        ) as async_http_client:
            CustomLogger.debug('Send verify access token request')
            verify_access_token_request = await VerifyAccessTokenRequestMapper.map_verify_access_token_request(
                access_token=access_token,
            )
            async with async_http_client.post(
                    url=self._verify_access_token_endpoint,
                    json=verify_access_token_request.model_dump(by_alias=True),
            ) as response:
                if response.status == status.HTTP_401_UNAUTHORIZED:
                    CustomLogger.error(f'Verify access token response: {response.text}')
                    raise InvalidAccessTokenError()
                elif response.status == status.HTTP_400_BAD_REQUEST:
                    CustomLogger.error(f'Verify access token response: {response.text}')
                    raise InvalidTokenError()
                elif response.status == status.HTTP_422_UNPROCESSABLE_ENTITY:
                    CustomLogger.error(f'Verify access token response: {response.text}')
                    raise ValidationError(data=await response.json(encoding=EncodingEnum.UTF_8.value))
                CustomLogger.debug('Verify access token request success')
                return await VerifyAccessTokenResponseMapper.map_from_http_response(response=response)
