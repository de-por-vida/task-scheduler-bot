import asyncio
from os import getenv
from dotenv import load_dotenv
from aiogram import Bot, Dispatcher
from Routers.routes import router, reminder_loop
from tables.create_tasks import create_table

load_dotenv()
TOKEN = getenv('BOT_TOKEN')

dp = Dispatcher()
dp.include_router(router)


async def main():
    bot = Bot(token=TOKEN)
    await create_table()

    asyncio.create_task(reminder_loop(bot))

    print('start..')

    await dp.start_polling(bot)

if __name__ == '__main__':
    asyncio.run(main())


