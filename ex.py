import requests

headers = {
    "Authorization": "Bearer epa4<1I8!RnP"
}

response = requests.get(
    "http://localhost:8000/session-history/default",
    headers=headers
)

print(response.json())