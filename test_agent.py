import requests

print("Testing /stats endpoint...")
try:
    r = requests.get("http://127.0.0.1:9009/stats")
    print("Status:", r.status_code)
    print("Response:", r.text)
except Exception as e:
    print("Error:", e)

print("\nTesting /geoasn endpoint...")
try:
    r = requests.get("http://127.0.0.1:9009/geoasn", params={"ip": "8.8.8.8"})
    print("Status:", r.status_code)
    print("Response:", r.text)
except Exception as e:
    print("Error:", e)