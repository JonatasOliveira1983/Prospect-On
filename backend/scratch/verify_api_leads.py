import urllib.request
import json

url = "http://localhost:8002/api/leads"
with urllib.request.urlopen(url, timeout=5) as res:
    data = json.loads(res.read().decode())
    print(f"Total leads na API: {len(data)}")
    for i, l in enumerate(data):
        print(f"[{i+1}] ID: {l.get('id')} | Name: {l.get('name')} | Cat: {l.get('categoria_demanda')} | Fav: {l.get('is_favorite')}")
