#!/usr/bin/env python3
"""Attach an existing media file to a Book record without copying.

Usage:
  python scripts/attach_file_to_book.py <book_id> image|file <relative_media_path>

Example:
  python scripts/attach_file_to_book.py 1 image book_images/avatar_book-sm.png
  python scripts/attach_file_to_book.py 1 file books/ACT_2_CM.pdf
"""
import os
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'djangoproject.settings')
import django
django.setup()

from myapp.models import Book

def main(argv):
    if len(argv) != 4:
        print('Usage: attach_file_to_book.py <book_id> image|file <relative_media_path>')
        return
    book_id = int(argv[1])
    field = argv[2]
    rel = argv[3]
    b = Book.objects.get(pk=book_id)
    if field == 'image':
        b.image.name = rel
    elif field == 'file':
        b.file.name = rel
    else:
        print('Field must be image or file')
        return
    b.save()
    print('Updated book', b.id, b.title, 'set', field, '->', rel)

if __name__ == '__main__':
    main(sys.argv)
