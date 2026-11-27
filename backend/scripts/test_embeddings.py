
import json
from urllib.request import Request, urlopen


OLLAMA_URL = "http://localhost:11434/api/embed"
MODEL_NAME = "nomic-embed-text"

payload = {
    "model": MODEL_NAME,
    "input": "VPN connection failed. Check your internet connection."
}

request = Request(
    OLLAMA_URL,
    data=json.dumps(payload).encode("utf-8"),
    headers={"Content-Type": "application/json"},
    method="POST",
)

with urlopen(request, timeout=120) as response:
    result = json.loads(response.read().decode("utf-8"))

embedding = result["embeddings"][0]

print("Model:", MODEL_NAME)
print("Embedding dimensions:", len(embedding))
print("First 5 values:", embedding[:5])
