from aiogram.fsm.state import State, StatesGroup


class TextGreeting(StatesGroup):
    recipient = State()
    name = State()
    relation = State()
    sender = State()
    style = State()
    length = State()
    language = State()


class MediaFlow(StatesGroup):
    mode = State()
    details = State()
