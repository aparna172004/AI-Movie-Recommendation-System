import requests

urls = [
    "https://www.google.com",
    "https://api.themoviedb.org/3/search/movie?api_key=ea218007c16288b95df0fb5624e39dc5&query=Avatar"
]

for url in urls:
    try:
        r = requests.get(url, timeout=10)
        print(f"SUCCESS: {url}")
        print("Status:", r.status_code)
    except Exception as e:
        print(f"ERROR: {url}")
        print(e)