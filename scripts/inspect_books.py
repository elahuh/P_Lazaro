#!/usr/bin/env python3
import os
import sys
from pathlib import Path

# Ensure project root is on sys.path so Django can import the settings module
BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'djangoproject.settings')
import django
django.setup()

from myapp.models import Book

BASE = Path(__file__).resolve().parent.parent
MEDIA = Path(getattr(__import__('djangoproject.settings', fromlist=['MEDIA_ROOT']), 'MEDIA_ROOT'))

qs = Book.objects.all()
MEDIA = Path(getattr(__import__('djangoproject.settings', fromlist=['MEDIA_ROOT']), 'MEDIA_ROOT'))
print(f'Found {qs.count()} Book records')
for b in qs:
    img = b.image.name if b.image else None
    f = b.file.name if b.file else None
    # Resolve paths relative to MEDIA_ROOT so we check actual uploaded locations
    img_path = (MEDIA / img) if img and not os.path.isabs(img) else (Path(img) if img else None)
    file_path = (MEDIA / f) if f and not os.path.isabs(f) else (Path(f) if f else None)
    print('---')
    print('id:', b.id)
    print('title:', b.title)
    print('image field:', img)
    print(' image exists:', img_path.exists() if img_path else False, '->', img_path)
    print('file field:', f)
    print(' file exists:', file_path.exists() if file_path else False, '->', file_path)

print('\nMedia root is:', MEDIA)
print('Media folder listing (first-level):')
if MEDIA.exists():
    for p in sorted(MEDIA.iterdir()):
        print('-', p.name)
else:
    print('Media folder does not exist at', MEDIA)
