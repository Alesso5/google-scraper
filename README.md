# Google Search Scraper

Flask aplikace pro vyhledávání organických výsledků Google přes SerpAPI.

## Spuštění lokálně

```bash
pip install -r requirements.txt
export SERPAPI_KEY=váš_klíč
python app.py
```

Otevřete http://localhost:5000

## Spuštění přes Docker

```bash
docker-compose up
```

## Testy

```bash
python -m unittest tests/test_app.py -v
```

## Použití

1. Zadejte klíčové slovo do inputu
2. Klikněte Hledat
3. Exportujte výsledky jako JSON nebo CSV

## Deploy (Render.com)

1. Pushněte kód na GitHub
2. Propojte repozitář s Render.com
3. Nastavte env proměnnou SERPAPI_KEY
