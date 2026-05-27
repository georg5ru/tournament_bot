TEXTS = {
    "welcome": (
        "👋 Hi, {name}!\n\n"
        "🏆 <b>{tournament}</b>\n\n"
        "{description}\n\n"
        "Tap the button below to register."
    ),
    "already_registered": (
        "You are already registered.\n"
        "Status: <b>{status}</b>"
    ),
    "ask_nickname": "Enter your in-game nickname:",
    "ask_username": (
        "Enter your Telegram @username.\n"
        "Send «-» to use current: @{current}"
    ),
    "ask_game": "Select or type your game discipline:",
    "ask_region": "Enter your region / country:",
    "ask_age": "Enter your age (number):",
    "ask_contact": (
        "Enter a contact (email, Discord, etc.).\n"
        "Or send «-» to skip."
    ),
    "invalid_age": "Age must be a number between 10 and 99. Try again:",
    "registration_saved": (
        "✅ Form saved!\n\n"
        "Subscribe to all required channels and tap «Check subscription»."
    ),
    "registration_resume_pending": (
        "Your form is already saved. The last step is confirming subscription to required channels."
    ),
    "channels_header": "📢 Required channels:",
    "subscribe_required": (
        "❌ To complete registration, subscribe to <b>all</b> channels:\n"
        "{missing}"
    ),
    "subscription_bot_error": (
        "⚠️ Subscription check is unavailable due to bot settings:\n"
        "{errors}\n\n"
        "Tell the organizer: the bot must be an <b>administrator</b> in each channel."
    ),
    "subscription_ok": (
        "✅ Subscription verified!\n\n"
        "Registration confirmed. Your one-time link to the private tournament channel:\n"
        "{link}\n\n"
        "⚠️ Link is single-use and valid for {hours} h."
    ),
    "invite_already": "Link was already issued:\n{link}",
    "no_channels": "Required channels list is empty. Contact organizers.",
    "not_registered": "Please register first: /start",
    "btn_register": "Register",
    "btn_check_sub": "Check subscription",
    "btn_skip": "Skip",
    "btn_lang_en": "🇬🇧 English",
    "btn_lang_ru": "🇷🇺 Русский",
    "games": ["CS2", "Dota 2", "Valorant", "League of Legends", "Other"],
    "status_pending": "pending subscription check",
    "status_approved": "approved",
    "admin_only": "Admins only.",
    "admin_menu": (
        "🛠 <b>Admin panel</b>\n\n"
        "Total: {total}\n"
        "Approved: {approved}\n"
        "Pending: {pending}\n\n"
        "Commands:\n"
        "/participants — list (last 20)\n"
        "/export_csv — CSV export\n"
        "/export_xlsx — XLSX export\n"
        "/broadcast — broadcast (reply to a message)\n"
        "/channels — channel list\n"
        "/add_channel — add channel\n"
        "/remove_channel — remove channel\n"
        "/game_channels — discipline chats\n"
        "/set_game_channel — map chat to discipline\n"
        "/remove_game_channel — remove discipline chat\n"
        "/verify_channels — verify bot access to channels\n"
        "/stats — statistics"
    ),
    "admin_add_channel": (
        "Send channel data as:\n"
        "<code>chat_id|Title|https://t.me/...</code>\n\n"
        "chat_id — channel ID (-100...) or @username\n"
        "Bot must be a channel administrator."
    ),
    "admin_channel_added": "Channel added: {title} (ID: {chat_id})",
    "admin_channel_resolve_error": "Channel not found: {error}",
    "admin_channel_bot_error": (
        "Channel found, but bot cannot check subscriptions:\n{error}"
    ),
    "admin_game_channels_empty": "No discipline chats configured yet.",
    "admin_game_channels_list_header": "Discipline chats:",
    "admin_set_game_channel": (
        "Send data as:\n"
        "<code>Discipline|chat_id|Chat title|https://t.me/...</code>\n\n"
        "Example:\n"
        "<code>Dota 2|-1001234567890|Dota 2 Private|https://t.me/dota_private</code>"
    ),
    "admin_game_channel_set_done": (
        "Discipline chat saved:\n"
        "{game} -> {title} ({chat_id})"
    ),
    "admin_remove_game_channel": (
        "Send record ID from /game_channels or discipline name."
    ),
    "admin_game_channel_not_found": "Discipline chat not found.",
    "admin_game_channel_removed": "Discipline chat removed: {game}.",
    "admin_channel_removed": "Channel removed.",
    "admin_broadcast_usage": "Reply to a message with /broadcast to send it to all participants.",
    "admin_broadcast_done": "Broadcast done. Sent: {sent}, failed: {failed}",
    "throttled": "Please wait before the next action.",
    "error_api": "Telegram API error. Try again later.",
    "error_config": "Private channel is not configured. Contact admin.",
}
