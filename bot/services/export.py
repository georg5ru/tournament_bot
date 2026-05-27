import csv
import io
from datetime import datetime

from openpyxl import Workbook
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from bot.database.models import Participant


async def fetch_all_participants(session: AsyncSession) -> list[Participant]:
    result = await session.execute(
        select(Participant).order_by(Participant.registration_date.desc())
    )
    return list(result.scalars().all())


def participants_to_csv(participants: list[Participant]) -> bytes:
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(
        [
            "user_id",
            "username",
            "nickname",
            "game",
            "region",
            "age",
            "contact",
            "status",
            "subscription_verified",
            "invite_link_issued",
            "registration_date",
        ]
    )
    for p in participants:
        writer.writerow(
            [
                p.user_id,
                p.username or "",
                p.nickname,
                p.game,
                p.region,
                p.age,
                p.contact or "",
                p.status,
                p.subscription_verified,
                p.invite_link_issued,
                p.registration_date.isoformat() if p.registration_date else "",
            ]
        )
    return output.getvalue().encode("utf-8-sig")


def participants_to_xlsx(participants: list[Participant]) -> bytes:
    wb = Workbook()
    ws = wb.active
    ws.title = "Participants"
    headers = [
        "user_id",
        "username",
        "nickname",
        "game",
        "region",
        "age",
        "contact",
        "status",
        "subscription_verified",
        "invite_link_issued",
        "registration_date",
    ]
    ws.append(headers)
    for p in participants:
        ws.append(
            [
                p.user_id,
                p.username or "",
                p.nickname,
                p.game,
                p.region,
                p.age,
                p.contact or "",
                p.status,
                p.subscription_verified,
                p.invite_link_issued,
                p.registration_date.isoformat() if p.registration_date else "",
            ]
        )
    buffer = io.BytesIO()
    wb.save(buffer)
    return buffer.getvalue()
