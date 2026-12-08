from httpx import AsyncClient
import pytest

from app.core.services.auth.dto import UserJWTData
from tests.support.http import api_path


@pytest.mark.integration
@pytest.mark.chats
@pytest.mark.asyncio
class TestAuthsHttpEndpoints:
    # async def test_register(
    #     self,
    #     client: AsyncClient,
    #     user_jwt: UserJWTData,
    #     create_auth_headers,
    # ) -> None:
    #     headers = create_auth_headers(user_jwt)
    #     send_resp = await client.post(
    #         api_path(f"users/register/"),
    #         json={
    #             "email": "welcome2038@gmail.com",
    #             "username": "forgot",
    #             "password": "Test1234!",
    #             "password_repeat": "Test1234!"
    #         },
    #         headers=headers,
    #     )
        ...