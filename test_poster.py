import requests

API_KEY = "ea218007c16288b95df0fb5624e39dc5"
BASE_URL = "https://api.themoviedb.org/3"

url = f"{BASE_URL}/search/movie"

params = {
    "api_key": API_KEY,
    "query": "Avatar"
}

response = requests.get(url, params=params)

print(response.status_code)
print(response.json())