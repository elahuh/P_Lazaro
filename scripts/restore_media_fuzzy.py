#!/usr/bin/env python3
"""Fuzzy matching script to attach unlinked media files to Book records.

This will compute similarity between book titles and filenames and attach
matches with a ratio >= 0.75. It avoids overwriting existing image/file
assignments and avoids reusing the same file for multiple books.
"""
import os
import sys
from pathlib import Path
from difflib import SequenceMatcher

BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'djangoproject.settings')
import django
django.setup()

from myapp.models import Book

MEDIA = Path(__import__('djangoproject.settings', fromlist=['MEDIA_ROOT']).MEDIA_ROOT)
IMG_DIR = MEDIA / 'book_images'

def norm(s: str) -> str:
    return ''.join(ch for ch in (s or '').lower() if ch.isalnum())

def best_file_for_title(title, candidates):
    best = None
    best_score = 0.0
    tnorm = norm(title)
    for p in candidates:
        name = p.stem
        score = SequenceMatcher(None, tnorm, norm(name)).ratio()
        if score > best_score:
            best_score = score
            best = p
    return best, best_score

def main():
    if not IMG_DIR.exists():
        print('No image dir at', IMG_DIR)
        return

    # Build list of candidate files not already referenced by any Book
    referenced = set()
    for b in Book.objects.all():
        if b.image and b.image.name:
            referenced.add((b.image.name.split('/')[-1]))

    candidates = [p for p in sorted(IMG_DIR.glob('*')) if p.name not in referenced]
    print('Candidates:', len(candidates))

    applied = []
    for b in Book.objects.filter(image=''):
        if not candidates:
            break
        best, score = best_file_for_title(b.title or '', candidates)
        if best and score >= 0.75:
            rel = os.path.join('book_images', best.name).replace('\\','/')
            b.image.name = rel
            b.save()
            applied.append((b.id, b.title, best.name, round(score,3)))
            # remove used file from candidates
            candidates = [p for p in candidates if p.name != best.name]

    print('\nApplied:')
    for a in applied:
        print('-', a)

    print('\nRemaining unlinked images:')
    for p in candidates:
        print('-', p.name)

if __name__ == '__main__':
    main()
