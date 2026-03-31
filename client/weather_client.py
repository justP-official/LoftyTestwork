import os

import httpx
from dotenv import load_dotenv, find_dotenv

from client.exceptions import ClientError


load_dotenv(find_dotenv(".env"))


class WeatherClient:

    def __init__(
            self,
            base_url,
            timeout: int = 10
    ) -> None:
        self._client = httpx.AsyncClient(
            base_url=base_url,
            headers={
                "Authorization": f"Bearer {os.getenv('API_KEY')}",
            },
            timeout=timeout,
        )

    async def _close(self):
        await self._client.aclose()

    async def _request(
            self,
            method: str,
            url: str,
            **kwargs: dict
    ) -> httpx.Response:
        """
        Общий метод для выполнения запросов.

        :param method: HTTP метод
        :param url: Endpoint, на который отправится запрос
        :param kwargs: Параметры запроса
        :return: Объект ответа
        """
        try:
            response = await self._client.request(method, url, **kwargs)
            response.raise_for_status()
            return response
        except httpx.TimeoutException as e:
            raise ClientError("API не отвечает") from e
        except httpx.HTTPStatusError as e:
            raise ClientError(f"HTTP {e.response.status_code}") from e
        except httpx.HTTPError as e:
            raise ClientError("Ошибка сети") from e

    async def get_city_key(
            self,
            city: str
    ) -> str|None:
        """
        Метод для получения идентификатора города.

        Смотри документацию https://developer.accuweather.com/core-weather/text-search#city-search

        :param city: Название города.
        :return: Идентификатор города или None
        """
        try:
            response = await self._request(
                method="GET",
                url="locations/v1/cities/search",
                params={
                    "q": city
                },
            )

            response_json = response.json()

            if response_json:
                city_key = response_json[0]["Key"]
                return city_key
        except ClientError:
            return None

    async def get_weather(
            self,
            city: str
    ) -> str|None:
        """
        Метод для получения прогноза погоды.

        Смотри документацию https://developer.accuweather.com/core-weather/location-key-currentconditions

        :param city: Название города.
        :return: Прогноз погоды
        """
        city_key = await self.get_city_key(city)

        if not city_key:
            return "Город не найден"

        try:
            response = await self._request(
                method="GET",
                url=f"currentconditions/v1/{city_key}",
                params = {
                    "language": "ru-ru",
                    "details": True
                }
            )

            json_response = response.json()

            if json_response:
                temp = json_response[0]["Temperature"]["Metric"]["Value"]
                unit = json_response[0]["Temperature"]["Metric"]["Unit"]
                description = json_response[0]["WeatherText"]

                return f"{temp}°{unit} {description}"
        except ClientError:
            return "Не удалось получить данные"
