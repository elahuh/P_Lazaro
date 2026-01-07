#!/usr/bin/env python3
import os, sys
from pathlib import Path
BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'djangoproject.settings')
import django
django.setup()
from myapp.models import Book

# Update book with id=1 (or first book) to test saving
b = Book.objects.first()
if not b:
    print('No Book records found')
else:
    print('Before:', b.id, b.title)
    b.title = b.title + ' [TEST]' if b.title else 'Test Title'
    b.save()
    print('After:', b.id, b.title)
