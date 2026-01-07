#!/usr/bin/env python3
"""Create three research books and attach existing cover images from media/book_images/."""
import os
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'djangoproject.settings')
import django
django.setup()

from myapp.models import Book
from django.core.files import File
from django.utils import timezone

BOOKS = [
    {
        'title': 'Qualitative Research Methods: A Practical Guide',
        'author': 'A. Researcher',
        'description': 'An approachable introduction to qualitative methods used in social science research.',
        'image': 'avatar_book-sm.png',
        'external_url': 'https://openlibrary.org/'
    },
    {
        'title': 'Advanced Data Visualization for Research',
        'author': 'B. Analyst',
        'description': 'Techniques and best practices for communicating research results with visualizations.',
        'image': 'l_covers_0012_51.zipfile0012516369-L.jpg',
        'external_url': 'https://openlibrary.org/'
    },
    {
        'title': 'Human-Centered Experimental Design',
        'author': 'C. Designer',
        'description': 'Designing experiments and studies that respect participants and yield robust results.',
        'image': 'l_covers_0014_61.zipfile0014615410-L.jpg',
        'external_url': 'https://openlibrary.org/'
    }
]

MEDIA_IMG_DIR = BASE / 'media' / 'book_images'

def run():
    created = []
    for item in BOOKS:
        b = Book.objects.create(
            title=item['title'][:100],
            author=item['author'][:100],
            description=item['description'],
            published_date=timezone.now().date(),
            external_url=item.get('external_url')
        )
        img_name = item.get('image')
        if img_name:
            img_path = MEDIA_IMG_DIR / img_name
            if img_path.exists():
                with open(img_path, 'rb') as f:
                    b.image.save(img_name, File(f), save=True)
            else:
                print('Warning: image not found:', img_path)
        created.append((b.id, b.title))
        print('Created book:', b.id, b.title)
    print('\nCreated total:', len(created))

if __name__ == '__main__':
    run()
