# LoftyTestwork

## Как запустить

### Клонируйте репозиторий

`git clone https://github.com/justP-official/LoftyTestwork.git`

### Установите зависимости

`pip install -r requirements.txt`

### Переименуйте файл 

`.env.example` в `.env` и заполните необходимые данные:

API_KEY=<YOUR_KEY>

#### Где взять API_KEY?

1. Зарегистрируйтесь на https://developer.accuweather.com/home
2. Активируйте Free Trial
3. PROFIT!

### Запустите

```bash
python weather.py <city>
```

city - необходимый город (на английском)

## Стэк

- Python >= 3.14
- httpx
- Accuweather Core Weather API