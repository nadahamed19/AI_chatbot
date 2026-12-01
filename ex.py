import os
from dotenv import load_dotenv
import requests

load_dotenv()
token = os.getenv("API_BEARER_TOKEN")
if not token:
    raise ValueError("API_BEARER_TOKEN is not set in the environment or .env file.")

headers = {
    "Authorization": f"Bearer {token}",
}

response = requests.get(
    "http://localhost:8000/session-history/default",
    headers=headers,
)

print(response.json())