import requests

response = requests.post(
    "https://solver.7crawl.com/solver/fetch",
    headers={"X-Api-Key": "YOUR_API_KEY"},
    json={
        "url": "https://visa.vfsglobal.com/ago/en/prt/login",
        "method": "GET",
        "session": "auto",
    },
    timeout=180,
)
response.raise_for_status()
result = response.json()
print(result["status"])