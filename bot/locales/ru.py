TEXTS = {
    "welcome": (
        "👋 Привет, {name}!\n\n"
        "🏆 <b>{tournament}</b>\n\n"
        "{description}\n\n"
        "Нажмите кнопку ниже, чтобы зарегистрироваться."
    ),
    "already_registered": (
        "Вы уже зарегистрированы.\n"
        "Статус: <b>{status}</b>"
    ),
    "ask_nickname": "Введите ваш игровой никнейм:",
    "ask_username": (
        "Укажите ваш Telegram @username.\n"
        "Можно отправить «-» чтобы использовать текущий: @{current}"
    ),
    "ask_game": "Выберите или введите игровую дисциплину:",
    "ask_region": "Укажите регион / страну:",
    "ask_age": "Укажите ваш возраст (число):",
    "ask_contact": (
        "Укажите контакт для связи (email, Discord и т.д.).\n"
        "Или отправьте «-» чтобы пропустить."
    ),
    "invalid_age": "Возраст должен быть числом от 10 до 99. Попробуйте снова:",
    "registration_saved": (
        "✅ Анкета сохранена!\n\n"
        "Подпишитесь на все обязательные каналы и нажмите «Проверить подписку»."
    ),
    "registration_resume_pending": (
        "Вы уже заполнили анкету. Осталось подтвердить подписку на обязательные каналы."
    ),
    "channels_header": "📢 Обязательные каналы для подписки:",
    "subscribe_required": (
        "❌ Для завершения регистрации подпишитесь на <b>все</b> каналы:\n"
        "{missing}"
    ),
    "subscription_bot_error": (
        "⚠️ Проверка подписки временно недоступна из-за настроек бота:\n"
        "{errors}\n\n"
        "Сообщите организатору: бот должен быть <b>администратором</b> каждого канала."
    ),
    "subscription_ok": (
        "✅ Подписка подтверждена!\n\n"
        "Регистрация подтверждена. Вот ваша ссылка для входа в приватный канал турнира:\n"
        "{link}\n\n"
        "⚠️ Ссылка одноразовая и действует {hours} ч."
    ),
    "invite_already": "Ссылка уже была выдана ранее:\n{link}",
    "no_channels": "Список обязательных каналов пока пуст. Обратитесь к организаторам.",
    "not_registered": "Сначала пройдите регистрацию: /start",
    "btn_register": "Зарегистрироваться",
    "btn_check_sub": "Проверить подписку",
    "btn_skip": "Пропустить",
    "btn_lang_en": "🇬🇧 English",
    "btn_lang_ru": "🇷🇺 Русский",
    "games": ["CS2", "Dota 2", "Valorant", "League of Legends", "Другое"],
    "status_pending": "ожидает проверки подписки",
    "status_approved": "подтверждена",
    "admin_only": "Команда доступна только администраторам.",
    "admin_menu": (
        "🛠 <b>Админ-панель</b>\n\n"
        "Всего: {total}\n"
        "Подтверждено: {approved}\n"
        "Ожидают подписку: {pending}\n\n"
        "Команды:\n"
        "/participants — список (последние 20)\n"
        "/export_csv — экспорт CSV\n"
        "/export_xlsx — экспорт XLSX\n"
        "/broadcast — рассылка (ответьте на сообщение)\n"
        "/channels — список каналов\n"
        "/add_channel — добавить канал\n"
        "/remove_channel — удалить канал\n"
        "/game_channels — чаты дисциплин\n"
        "/set_game_channel — назначить чат дисциплине\n"
        "/remove_game_channel — удалить чат дисциплины\n"
        "/verify_channels — проверить доступ бота к каналам\n"
        "/stats — статистика"
    ),
    "admin_add_channel": (
        "Отправьте данные канала в формате:\n"
        "<code>chat_id|Название|https://t.me/...</code>\n\n"
        "chat_id — ID канала (-100...) или @username\n"
        "Бот должен быть администратором канала."
    ),
    "admin_channel_added": "Канал добавлен: {title} (ID: {chat_id})",
    "admin_channel_resolve_error": "Не удалось найти канал: {error}",
    "admin_channel_bot_error": (
        "Канал найден, но бот не может проверять подписку:\n{error}"
    ),
    "admin_game_channels_empty": "Чаты по дисциплинам пока не настроены.",
    "admin_game_channels_list_header": "Чаты по дисциплинам:",
    "admin_set_game_channel": (
        "Отправьте данные в формате:\n"
        "<code>Дисциплина|chat_id|Название чата|https://t.me/...</code>\n\n"
        "Пример:\n"
        "<code>Dota 2|-1001234567890|Dota 2 Private|https://t.me/dota_private</code>"
    ),
    "admin_game_channel_set_done": (
        "Чат дисциплины сохранён:\n"
        "{game} -> {title} ({chat_id})"
    ),
    "admin_remove_game_channel": (
        "Отправьте ID записи из /game_channels или название дисциплины."
    ),
    "admin_game_channel_not_found": "Чат дисциплины не найден.",
    "admin_game_channel_removed": "Чат дисциплины удалён: {game}.",
    "admin_channel_removed": "Канал удалён.",
    "admin_broadcast_usage": "Ответьте на сообщение командой /broadcast для рассылки.",
    "admin_broadcast_done": "Рассылка завершена. Отправлено: {sent}, ошибок: {failed}",
    "throttled": "Подождите немного перед следующим действием.",
    "error_api": "Ошибка Telegram API. Попробуйте позже.",
    "error_config": "Приватный канал не настроен. Обратитесь к администратору.",
}
