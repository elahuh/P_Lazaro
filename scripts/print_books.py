import os
import sys
import pathlib
import django
# Ensure project root is on sys.path
root = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'djangoproject.settings')
django.setup()
from myapp.models import Book
for b in Book.objects.all()[:20]:
    print(f"{b.id} | {b.title} | external_url={b.external_url}")
