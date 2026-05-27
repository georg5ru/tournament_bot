from aiogram.fsm.state import State, StatesGroup


class RegistrationStates(StatesGroup):
    nickname = State()
    username = State()
    game = State()
    region = State()
    age = State()
    contact = State()


class AdminStates(StatesGroup):
    add_channel = State()
    remove_channel = State()
    set_game_channel = State()
    remove_game_channel = State()
