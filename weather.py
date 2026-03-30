import asyncio

import httpx

from dotenv import load_dotenv, find_dotenv

load_dotenv(find_dotenv(".env"))


async def main():
    async with httpx.AsyncClient() as client:
        ...


asyncio.run(main())