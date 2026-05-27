# Telegram-бот регистрации на киберспортивный турнир

Бот регистрирует участников, проверяет подписку на обязательные каналы и выдаёт одноразовую invite-ссылку в приватный канал.

## Стек

- Python 3.11+
- [aiogram](https://docs.aiogram.dev/) 3.x
- SQLAlchemy (async) + SQLite / PostgreSQL
- openpyxl (экспорт XLSX)

## Возможности

| Функция | Описание |
|--------|----------|
| `/start` | Приветствие, описание турнира, кнопка «Зарегистрироваться» |
| Регистрация | FSM: никнейм, @username, дисциплина, регион, возраст, контакт |
| Проверка подписки | `getChatMember` для каждого обязательного канала |
| Invite-ссылка | `createChatInviteLink` — 1 использование, срок 24 ч (настраивается) |
| Чаты по дисциплинам | Отдельный приватный чат для каждой игры (опционально) |
| Админ-панель | Список, CSV/XLSX, рассылка, каналы, статистика |
| RU/EN | Переключение языка на экране `/start` |

## Быстрый старт

```bash
cd tournament-bot
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -r requirements.txt
copy .env.example .env          # заполните BOT_TOKEN, ADMIN_IDS, PRIVATE_CHANNEL_ID
python main.py
```

## Настройка `.env`

| Переменная | Описание |
|------------|----------|
| `BOT_TOKEN` | Токен от [@BotFather](https://t.me/BotFather) |
| `ADMIN_IDS` | Telegram ID админов через запятую |
| `PRIVATE_CHANNEL_ID` | ID приватного канала (`-100...`) |
| `PROXY_URL` | Опционально: прокси для Telegram API (`http://user:pass@host:port`) |
| `DATABASE_URL` | SQLite по умолчанию или PostgreSQL |
| `INVITE_LINK_EXPIRE_HOURS` | Срок действия ссылки (по умолчанию 24) |

## Требования к боту в Telegram

1. **Приватный канал турнира** — бот добавлен как **администратор** с правом «Приглашать пользователей».
2. **Обязательные каналы** — бот добавлен в каждый канал (достаточно прав на чтение участников / или админ).
3. Каналы добавляются командой `/add_channel` (админ) в формате:
   ```
   -1001234567890|Канал 1|https://t.me/your_channel
   ```
   или через `scripts/seed_channels.py`.

## Команды администратора

| Команда | Действие |
|---------|----------|
| `/admin` | Меню админ-панели |
| `/stats` | Статистика регистраций |
| `/participants` | Последние 20 участников |
| `/export_csv` | Экспорт в CSV |
| `/export_xlsx` | Экспорт в XLSX |
| `/broadcast` | Рассылка (ответ на сообщение) |
| `/channels` | Список обязательных каналов |
| `/add_channel` | Добавить канал |
| `/remove_channel` | Деактивировать канал |
| `/game_channels` | Список чатов по дисциплинам |
| `/set_game_channel` | Назначить чат для дисциплины |
| `/remove_game_channel` | Удалить чат дисциплины |

## Статусы участника

- `pending_subscription_check` — анкета заполнена, ждёт подписку
- `approved` — подписка подтверждена, ссылка выдана

## Отдельные чаты по дисциплинам

По умолчанию invite-ссылка создаётся в `PRIVATE_CHANNEL_ID`.

Если нужен отдельный чат для дисциплины:

1. Добавьте бота администратором в нужный чат дисциплины.
2. Выполните `/set_game_channel`.
3. Отправьте:
   ```
   Dota 2|-1001234567890|Dota 2 Private|https://t.me/dota_private
   ```

После этого участники с дисциплиной `Dota 2` будут получать invite именно в этот чат.

## Безопасность

- Одна регистрация на один `user_id` (PK в БД)
- Повторная выдача ссылки блокируется флагом `invite_link_issued`
- Лог действий в таблице `action_logs`
- Throttling middleware (задержка между запросами)
- Обработка ошибок Telegram API при проверке подписки и создании ссылки

## Структура проекта

```
tournament-bot/
├── main.py
├── bot/
│   ├── config.py
│   ├── states.py
│   ├── database/
│   ├── handlers/
│   ├── keyboards/
│   ├── locales/
│   ├── middlewares/
│   └── services/
├── scripts/
│   └── seed_channels.py
└── data/              # SQLite БД (создаётся автоматически)
```

## PostgreSQL

```env
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/tournament
```

Установите `asyncpg` (уже в `requirements.txt`).
