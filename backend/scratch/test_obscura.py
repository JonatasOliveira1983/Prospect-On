import os
import sys

p = r"C:\Users\jonat\Desktop\Sistemas 2026\1 - BASE Technológica\tools\obscura\obscura.exe"
print(f"Checking path: {p}", flush=True)
print(f"Exists: {os.path.exists(p)}", flush=True)

# Also let's check current date from python
from datetime import datetime
print(f"Current local date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", flush=True)
