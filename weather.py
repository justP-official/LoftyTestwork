import asyncio
import os
import sys

from dotenv import load_dotenv, find_dotenv

from client.exceptions import ClientError
from client.weather_client import WeatherClient


load_dotenv(find_dotenv(".env"))


API_URL = "https://dataservice.accuweather.com/"



async def main():
    async with WeatherClient(API_URL, os.environ.get("API_KEY")) as weather_client:
        try:
            city = sys.argv[1]  # получаем название города из аргументов командной строки

            weather = await weather_client.get_weather(city)

            if weather:
                print(f"{weather.get('temp')}°{weather.get('unit')} {weather.get('description')}")
            else:
                print("Город не найден")
        except ClientError as e:
            print(e)
        except IndexError:
            print("Введите название города")


if __name__ == "__main__":
    asyncio.run(main())
