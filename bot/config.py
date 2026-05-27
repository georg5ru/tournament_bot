import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

BOT_TOKEN = os.getenv("BOT_TOKEN", "")
ADMIN_IDS: set[int] = {
    int(x.strip())
    for x in os.getenv("ADMIN_IDS", "").split(",")
    if x.strip().isdigit()
}
PRIVATE_CHANNEL_ID = os.getenv("PRIVATE_CHANNEL_ID", "")
PROXY_URL = os.getenv("PROXY_URL", "").strip()
DATABASE_URL = os.getenv(
    "DATABASE_URL", f"sqlite+aiosqlite:///{DATA_DIR / 'tournament.db'}"
)
INVITE_LINK_EXPIRE_HOURS = int(os.getenv("INVITE_LINK_EXPIRE_HOURS", "24"))
THROTTLE_RATE = float(os.getenv("THROTTLE_RATE", "0.5"))
DEFAULT_LANG = os.getenv("DEFAULT_LANG", "ru")
TOURNAMENT_NAME = os.getenv("TOURNAMENT_NAME", "Киберспортивный турнир")
TOURNAMENT_DESCRIPTION = os.getenv(
    "TOURNAMENT_DESCRIPTION",
    "Регистрация на киберспортивный турнир. Заполните анкету, подпишитесь на каналы "
    "и получите одноразовую ссылку в приватный чат участников.",
)

VALID_MEMBER_STATUSES = {"member", "administrator", "creator"}
