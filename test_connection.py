
import asyncio
import aiohttp


async def main():
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(
                "https://api.telegram.org",
                timeout=15
            ) as response:
                print("HTTP Status:", response.status)
                print("اتصال Python به تلگرام برقرار است.")

    except Exception as error:
        print("خطای اتصال:")
        print(type(error).__name__)
        print(error)


asyncio.run(main())
