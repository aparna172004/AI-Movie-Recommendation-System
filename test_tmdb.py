import requests

url = "https://api.themoviedb.org/3/search/movie"

params = {
    "api_key": "ea218007c16288b95df0fb5624e39dc5",
    "query": "Avatar"
}

response = requests.get(url, params=params, timeout=30)

print(response.status_code)
print(response.text[:500])