import aiosqlite
from aiogram import Router, F, Bot
from aiogram.types import Message
from aiogram.filters import Command
from tables.create_tasks import create_table
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from form import Task
from datetime import datetime, timedelta
import asyncio



router = Router()


# reminder coroutine

async def reminder_loop(bot: Bot):
    while True:
        now = datetime.now()
        async with aiosqlite.connect('tasks.db') as db:
            async with db.cursor() as cur:
                await cur.execute("""
                    select user_id, task, deadline, task_id from tasks
                    where notify = 1
                    and is_done = 0
                """)
                rows = await cur.fetchall()

        for user_id, task, deadline_str, task_id in rows:



            try:
                deadline = datetime.strptime(deadline_str, '%d.%m.%Y %H:%M')

                if now < deadline <= now + timedelta(hours=1):
                    await bot.send_message(chat_id=user_id, text=f'<b><i>Через 1 час сгорит дедлайн </i></b>{task}!', parse_mode='HTML')

                    async with aiosqlite.connect('tasks.db') as db:
                        await db.execute("""
                            update tasks
                            set notify = 0
                            where task_id = ?
                        """, (task_id,))
                        await db.commit()


            except Exception as e:
                print(f'Ошибка в reminder {e}')
                continue

        await asyncio.sleep(600)



@router.message(Command('start'))
async def start(message: Message):
    await message.answer(f'Привет!\nЭто бот-планировщик задач. С его помощью ты сможешь:\n/add — добавить задачу с дедлайном\n/delete <id> - удалить задачу\n/list — список активных задач\n/completed - список выполненных задач\n/done <id> — отметить выполненной\n/remind — включить напоминание о дедлайнах')



@router.message(Command('add'))
async def add(message: Message, state: FSMContext):
    await state.update_data(user_id = message.from_user.id)
    await message.answer('Введите задачу')
    await state.set_state(Task.waiting_task)



@router.message(Task.waiting_task)
async def w_task(message: Message, state: FSMContext):
    await state.update_data(task=message.text)
    await message.answer('Введите дэдлайн:\nНапример: 25.06.2026 18:30')
    await state.set_state(Task.waiting_time)



@router.message(Task.waiting_time)
async def t_task(message: Message, state: FSMContext):
    now = datetime.now()
    try:
        deadline = datetime.strptime(message.text, '%d.%m.%Y %H:%M')
    except Exception:
        await message.answer('Введите дату в правильном формате!\n09.06.2026 19:30')
        return

    if deadline > now:
        await state.update_data(deadline=message.text)

        async with aiosqlite.connect('tasks.db') as db:
            async with db.cursor() as cur:
                data = await state.get_data()
                await cur.execute("""
                    insert into tasks(user_id, task, deadline) values (?, ?, ?)
    
                """, (data['user_id'], data['task'], data['deadline']))
            await db.commit()

            await message.answer('Вы успешно добавили задачу')
            await state.clear()

    elif deadline <=  now:
        await message.answer('Введите дату, которая еще не наступила!')

@router.message(Command('list'))
async def list_tasks(message: Message):
    async with aiosqlite.connect('tasks.db') as db:
        async with db.cursor() as cur:
            await cur.execute("""
                select task_id, task, deadline, is_done from tasks
                where user_id = ? and is_done = 0
                order by deadline
            """, (message.from_user.id,))

            rows = await cur.fetchall()

    if not rows:
        await message.answer('У вас пока нет задач.')
        return

    text_lines = []

    for task_id, task, deadline, is_done in rows:
        status = 'Done' if is_done == 1 else "In Progress"
        text_lines.append(f'{task_id}. {status}: {task}.\nСрок: до {deadline}.')

    text = '\n'.join(text_lines)


    await message.answer(f'<b><i>Ваши задачи:</i></b>\n{text}', parse_mode='HTML')



@router.message(Command('done'))
async def markdone(message: Message):
    parts = message.text.strip().split()

    if len(parts) != 2:
        await message.answer('Введите команду правильно!\n/done номер задачи')
        return

    if not parts[1].isdigit():
        await message.answer('Введите команду правильно!\n/done номер задачи')
        return

    task_id = int(parts[1])


    async with aiosqlite.connect('tasks.db') as db:
        async with db.cursor() as cur:
            await cur.execute("""
                update tasks
                set is_done = 1, notify = 0
                where task_id = ? and user_id = ?                  
            """, (task_id, message.from_user.id))
            await db.commit()

            if cur.rowcount == 0:
                await message.answer('Задача не найдена или уже выполнена.')
                return

    await message.answer(f'Задача номер {task_id} отмечена, как выполненная!')


@router.message(Command('remind'))
async def remind(message: Message):
    async with aiosqlite.connect('tasks.db') as db:
        async with db.cursor() as cur:
            await cur.execute("""
                update tasks
                set notify = 1
                where user_id = ?
            """, (message.from_user.id,))
            await db.commit()
    await message.answer('Вы успешно подписались на уведомлении о дедлайнах!')



@router.message(Command('completed'))
async def check_history(message: Message):
    async with aiosqlite.connect('tasks.db') as db:
        async with db.cursor() as cur:
            await cur.execute("""
                select task, is_done from tasks
                where user_id = ? and is_done = 1
                order by deadline
            """, (message.from_user.id,))

            rows = await cur.fetchall()

    if not rows:
        await message.answer('Вы еще не выполнили ни одной задачи!')
        return

    text_lines = []

    for task, is_done in rows:
        status = '✅' if is_done == 1 else "In Progress"
        text_lines.append(f'{status} {task}')

    text = '\n'.join(text_lines)

    await message.answer(text)


@router.message(Command('delete'))
async def delete_task(message: Message):
    parts = message.text.strip().split()

    if len(parts) != 2:
        await message.answer('Введите команду правильно!\n/delete номер задачи')
        return

    if not parts[1].isdigit():
        await message.answer('Введите команду правильно!\n/delete номер задачи')
        return


    task_id = int(parts[1])

    async with aiosqlite.connect('tasks.db') as db:
        async with db.cursor() as cur:
            await cur.execute("""
                delete from tasks
                where task_id = ? and user_id = ?
            """, (task_id, message.from_user.id))
            await db.commit()

            if cur.rowcount == 0:
                await message.answer('Задача не найдена!')
                return


    await message.answer(f'Задача номер {task_id} успешно удалена!')


@router.message(F.text)
async def text_filter(message: Message):
    await message.answer('Такой команды нет!')