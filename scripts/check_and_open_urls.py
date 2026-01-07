import os
import sys
import pathlib
import django
import requests
import webbrowser

# Setup Django
root = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'djangoproject.settings')
django.setup()

from myapp.models import Book

books = Book.objects.all()
if not books:
    print('No Book records found.')
    sys.exit(0)

reachable = []
print('Checking external URLs for books:')
for b in books:
    url = b.external_url
    if not url:
        print(f'{b.id}: "{b.title}" — no external_url')
        continue
    try:
        # Prefer HEAD to be gentle
        r = requests.head(url, allow_redirects=True, timeout=10)
        status = r.status_code
        if status >= 400:
            # try GET as fallback
            r = requests.get(url, allow_redirects=True, timeout=10)
            status = r.status_code
        print(f'{b.id}: "{b.title}" — {url} => {status}')
        if 200 <= status < 400:
            reachable.append((b.id, b.title, url, status))
    except Exception as e:
        print(f'{b.id}: "{b.title}" — {url} => ERROR: {e}')

if not reachable:
    print('\nNo reachable external URLs found.')
    sys.exit(0)

# Open the first reachable URL in the default browser to confirm
first = reachable[0]
print(f"\nOpening first reachable URL in your default browser: {first[1]} ({first[2]})")
webbrowser.open_new_tab(first[2])
print('Opened in browser.')
