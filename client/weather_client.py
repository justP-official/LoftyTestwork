import os
from typing import Any

import httpx

from client.exceptions import ClientError



class WeatherClient:

    def __init__(
            self,
            base_url: str,
            api_key: str,
            timeout: int = 10
    ) -> None:
        self._client = httpx.AsyncClient(
            base_url=base_url,
            headers={
                "Authorization": f"Bearer {api_key}",
            },
            timeout=timeout,
        )

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self._client.aclose()

    async def _request(
            self,
            method: str,
            url: str,
            **kwargs: Any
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
    ) -> str | None:
        """
        Метод для получения идентификатора города.

        Смотри документацию https://developer.accuweather.com/core-weather/text-search#city-search

        :param city: Название города.
        :return: Идентификатор города или None
        """

        response = await self._request(
            method="GET",
            url="locations/v1/cities/search",
            params={
                "q": city
            },
        )

        response_json = response.json()

        if not response_json:
            return None

        try:
            city_key = response_json[0]["Key"]
            return city_key
        except (IndexError, KeyError, TypeError) as e:
            raise ClientError("Неверный формат ответа") from e

    async def get_weather(
            self,
            city: str
    ) -> dict[str, str] | None:
        """
        Метод для получения прогноза погоды.

        Смотри документацию https://developer.accuweather.com/core-weather/location-key-currentconditions

        :param city: Название города.
        :return: Прогноз погоды
        """
        city_key = await self.get_city_key(city)

        if not city_key:
            return None

        response = await self._request(
            method="GET",
            url=f"currentconditions/v1/{city_key}",
            params = {
                "language": "ru-ru",
                "details": True
            }
        )

        json_response = response.json()

        if not json_response:
            return None
        try:
            data = {
                "temp": json_response[0]["Temperature"]["Metric"]["Value"],
                "unit": json_response[0]["Temperature"]["Metric"]["Unit"],
                "description": json_response[0]["WeatherText"]
            }

            return data
        except (IndexError, KeyError, TypeError) as e:
            raise ClientError("Неверный формат ответа") from e
