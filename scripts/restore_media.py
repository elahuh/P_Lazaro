#!/usr/bin/env python3
"""Heuristically attach existing media files in media/ to Book records.

Behavior:
- For each `Book` with missing `image` or `file`, attempt to match files found
  under `media/book_images` and `media/books` based on filename tokens and ISBN.
- If a confident unique match is found, assign the relative path to the
  `ImageField`/`FileField` (no file copy) and save the model.
- Prints a concise report of changes and skips ambiguous matches.

Run:
  .venv\Scripts\Activate.ps1
  python scripts\restore_media.py

Review the output before committing any further automated changes.
"""
import os
import sys
from pathlib import Path
import re

# ensure project root on path
BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'djangoproject.settings')
import django
django.setup()

from myapp.models import Book

from collections import defaultdict

MEDIA_ROOT = Path(__import__('djangoproject.settings', fromlist=['MEDIA_ROOT']).MEDIA_ROOT)
IMG_DIR = MEDIA_ROOT / 'book_images'
FILE_DIR = MEDIA_ROOT / 'books'

def tokens(s):
    s = (s or '').lower()
    # split on non-alphanum, remove short tokens
    parts = re.split(r'[^a-z0-9]+', s)
    return [p for p in parts if len(p) > 2]

def score_name_against_tokens(name, toks):
    n = name.lower()
    return sum(1 for t in toks if t in n)

def find_best_match(filename_list, book):
    name = (book.title or '')
    isbn = (book.isbn or '')
    toks = tokens(name)
    best = None
    best_score = 0
    for f in filename_list:
        score = score_name_against_tokens(f.name, toks)
        # boost when isbn appears
        if isbn and isbn in f.name:
            score += 5
        if score > best_score:
            best_score = score
            best = f
        elif score == best_score:
            # ambiguous, mark as None if tie
            best = None
    return best, best_score

def main():
    if not MEDIA_ROOT.exists():
        print('Media root not found at', MEDIA_ROOT)
        return

    img_files = sorted(IMG_DIR.glob('*')) if IMG_DIR.exists() else []
    book_files = sorted(FILE_DIR.glob('*')) if FILE_DIR.exists() else []

    books = list(Book.objects.all())
    print(f'Inspecting {len(books)} Book records')

    attached = []
    ambiguous = []

    # Build filename lists as Path objects with .name
    for b in books:
        changed = False
        if not b.image:
            best, score = find_best_match(img_files, b)
            if best and score >= 1:
                rel = os.path.join('book_images', best.name).replace('\\','/')
                b.image.name = rel
                changed = True
                attached.append((b.id, 'image', best.name, score))
            elif best is None and score > 0:
                ambiguous.append((b.id, 'image'))

        if not b.file:
            bestf, scoref = find_best_match(book_files, b)
            if bestf and scoref >= 1:
                relf = os.path.join('books', bestf.name).replace('\\','/')
                b.file.name = relf
                changed = True
                attached.append((b.id, 'file', bestf.name, scoref))
            elif bestf is None and scoref > 0:
                ambiguous.append((b.id, 'file'))

        if changed:
            b.save()

    print('\nSummary:')
    print('Attached:')
    for rec in attached:
        print('-', rec)
    if ambiguous:
        print('\nAmbiguous matches (skipped):')
        for a in ambiguous:
            print('-', a)

    print('\nRemaining books without image/file:')
    for b in Book.objects.all():
        if not b.image or not b.file:
            print('-', b.id, b.title, 'image=', bool(b.image), 'file=', bool(b.file))

if __name__ == '__main__':
    main()
