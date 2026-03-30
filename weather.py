import asyncio
import os
import sys

import httpx

from dotenv import load_dotenv, find_dotenv

load_dotenv(find_dotenv(".env"))


async def main():
    url = "https://dataservice.accuweather.com/"
    city = sys.argv[1]
    async with httpx.AsyncClient() as client:
        response = await client.get(
            url=f"{url}locations/v1/cities/search",
            params={
                "q": city,
            },
            headers={
                "Authorization": f"Bearer {os.getenv('API_KEY')}",
            }
        )
        json_r = response.json()
        key = json_r[0]["Key"]

        response_2 = await client.get(
            url=f"{url}currentconditions/v1/{key}",
            params={
                "language": "ru-ru",
                "details": True
            },
            headers={
                "Authorization": f"Bearer {os.getenv('API_KEY')}",
            }
        )

        json_r = response_2.json()
        temp = json_r[0]["Temperature"]["Metric"]["Value"]
        unit = json_r[0]["Temperature"]["Metric"]["Unit"]
        description = json_r[0]["WeatherText"]

        print(temp, unit, description)


asyncio.run(main())