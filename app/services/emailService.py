from pathlib import Path

from fastapi import HTTPException
from fastapi import status
from fastapi_mail import ConnectionConfig
from fastapi_mail import FastMail
from fastapi_mail import MessageSchema
from fastapi_mail import MessageType

from app import schemas
from app.core import settings


conf = ConnectionConfig(
    MAIL_USERNAME=settings.EMAIL_USERNAME,
    MAIL_PASSWORD=settings.EMAIL_PASSWORD,
    MAIL_FROM=settings.EMAIL_FROM,
    MAIL_PORT=settings.EMAIL_PORT,
    MAIL_SERVER=settings.EMAIL_HOST,
    MAIL_STARTTLS=False,
    MAIL_SSL_TLS=False,
    USE_CREDENTIALS=True,
    VALIDATE_CERTS=True,
    TEMPLATE_FOLDER=Path(__file__).parent.parent / "templates",
)


html = """
<p>Thanks for using Fastapi-mail</p>
"""


async def send_email(email_data_dict: schemas.EmailBase):
    try:
        message = MessageSchema(
            subject=email_data_dict.get("subject"),
            recipients=email_data_dict.get("email"),
            template_body=email_data_dict.get("body"),
            subtype=MessageType.html,
        )

        fm = FastMail(conf)
        await fm.send_message(
            message, template_name=email_data_dict.get("template_name")
        )
        return schemas.EmailOut(
            status_code=status.HTTP_200_OK,
            detail="email has been sent",
            **email_data_dict,
        )

    except Exception as e:
        print(e)
        raise HTTPException(
            detail="Could not send email", status_code=status.HTTP_400_BAD_REQUEST
        )
