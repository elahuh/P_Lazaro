import os
import sys
import pathlib
import django
import requests

# Setup Django
root = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'djangoproject.settings')
django.setup()

from myapp.models import Book

OL_SEARCH_URL = 'https://openlibrary.org/search.json'
OL_WORK_URL = 'https://openlibrary.org'

books = Book.objects.filter(external_url__isnull=True)[:50]
print(f'Found {books.count()} books without external_url (showing up to 50)')

for b in books:
    q = b.title
    params = {'q': q}
    try:
        r = requests.get(OL_SEARCH_URL, params=params, timeout=10)
        r.raise_for_status()
        data = r.json()
    except Exception as e:
        print(f'Failed search for "{b.title}": {e}')
        continue
    docs = data.get('docs', [])
    if not docs:
        print(f'No results for "{b.title}"')
        continue
    # Try to pick best match: same title and matching author
    chosen = None
    for doc in docs:
        t = doc.get('title','').lower()
        if t == b.title.lower():
            chosen = doc
            break
    if not chosen:
        chosen = docs[0]
    key = chosen.get('key')
    if key:
        b.external_url = OL_WORK_URL + key
        b.save()
        print(f'Updated {b.id} | {b.title} -> {b.external_url}')
    else:
        print(f'No key for best match of "{b.title}"')
