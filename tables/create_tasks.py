import asyncio
import aiosqlite
from datetime import datetime




async def create_table():
    async with aiosqlite.connect('tasks.db') as conn:
        async with conn.cursor() as cur:
            await cur.execute('''CREATE TABLE if not exists tasks (
                task_id integer PRIMARY KEY AUTOINCREMENT,
                user_id int,
                task text,
                deadline datetime,
                is_done integer default 0,
                notify integer default 1)
            ''')
            await conn.commit()
