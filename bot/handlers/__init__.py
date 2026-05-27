from aiogram import Router

from bot.handlers import admin, registration, start, subscription


def setup_routers() -> Router:
    root = Router()
    root.include_router(start.router)
    root.include_router(registration.router)
    root.include_router(subscription.router)
    root.include_router(admin.router)
    return root
