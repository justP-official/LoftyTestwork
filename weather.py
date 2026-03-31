import asyncio
import sys

from client.weather_client import WeatherClient


API_URL = "https://dataservice.accuweather.com/"


async def main():
    weather_client = WeatherClient(API_URL)

    city = sys.argv[1]  # получаем название города из аргументов командной строки

    result = await weather_client.get_weather(city)

    print(result)


if __name__ == "__main__":
    asyncio.run(main())
