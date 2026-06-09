from aiogram.fsm.state import State, StatesGroup

class Task(StatesGroup):
    user_id = State()
    waiting_task = State()
    waiting_time = State()