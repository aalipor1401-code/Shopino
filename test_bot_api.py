
import asyncio
from aiogram import Bot
from config.settings import settings


async def main():
    bot = Bot(token=settings.BOT_TOKEN)

    try:
        me = await bot.get_me()
        print("اتصال موفق!")
        print("Bot username:", me.username)

    except Exception as error:
        print("خطا:", type(error).__name__)
        print(error)

    finally:
        await bot.session.close()


asyncio.run(main())
