import urllib.request
import json

url = 'https://api.github.com/users/JonatasOliveira1983/repos?per_page=50&sort=updated'
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
try:
    with urllib.request.urlopen(req) as r:
        repos = json.loads(r.read().decode('utf-8'))
        print(f"Total repos found for JonatasOliveira1983: {len(repos)}")
        for repo in repos:
            print(f"- {repo['name']} (updated at {repo['updated_at']}) | description: {repo.get('description')}")
except Exception as e:
    print('Error accessing GitHub API:', e)
