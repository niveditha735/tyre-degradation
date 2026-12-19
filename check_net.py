import requests

tests = {
    "F1 live timing": "https://livetiming.formula1.com/static/2024/Index.json",
    "Jolpica (Ergast)": "https://api.jolpi.ca/ergast/f1/2024/1/results.json",
}
for name, url in tests.items():
    try:
        r = requests.get(url, timeout=20)
        print(name, "->", r.status_code)
    except Exception as e:
        print(name, "-> FAILED:", type(e).__name__, str(e)[:150])
