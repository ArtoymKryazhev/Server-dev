from src.controllers import SMTPController
from src.dependencies import add_smtp_controller


@add_smtp_controller
async def send_login_email_message_task(
        email_to: str,
        username: str,
        smtp_controller: SMTPController,
) -> None:
    """Фоновая задача отправки сообщения об успешном входе в приложения на почту пользователя.

    :param email_to: Почта адресата.
    :param username: Имя пользователя.
    :param smtp_controller: Контроллер для работы с SMTP.
    :return: None.
    """
    await smtp_controller.send_login_message(email_to=email_to, username=username)
