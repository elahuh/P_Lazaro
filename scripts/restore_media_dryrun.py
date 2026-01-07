#!/usr/bin/env python3
"""Dry-run of media restore: propose matches of media files to Book records without saving.

Usage: python scripts/restore_media_dryrun.py
"""
import os
import sys
from pathlib import Path
import re

BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'djangoproject.settings')
import django
django.setup()

from myapp.models import Book

MEDIA_ROOT = Path(__import__('djangoproject.settings', fromlist=['MEDIA_ROOT']).MEDIA_ROOT)
IMG_DIR = MEDIA_ROOT / 'book_images'
FILE_DIR = MEDIA_ROOT / 'books'

def tokens(s):
    s = (s or '').lower()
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
    tie = False
    for f in filename_list:
        score = score_name_against_tokens(f.name, toks)
        if isbn and isbn in f.name:
            score += 5
        if score > best_score:
            best_score = score
            best = f
            tie = False
        elif score == best_score and best is not None:
            tie = True
    if tie:
        return None, best_score, True
    return best, best_score, False

def main():
    if not MEDIA_ROOT.exists():
        print('Media root not found at', MEDIA_ROOT)
        return
    img_files = sorted(IMG_DIR.glob('*')) if IMG_DIR.exists() else []
    book_files = sorted(FILE_DIR.glob('*')) if FILE_DIR.exists() else []
    books = list(Book.objects.all())
    proposals = []
    ambiguous = []
    for b in books:
        # image
        if not b.image:
            best, score, tie = find_best_match(img_files, b)
            if best and score >= 1 and not tie:
                proposals.append((b.id, b.title, 'image', best.name, score))
            elif tie or (best is None and score > 0):
                ambiguous.append((b.id, b.title, 'image'))
        # file
        if not b.file:
            bestf, scoref, tief = find_best_match(book_files, b)
            if bestf and scoref >= 1 and not tief:
                proposals.append((b.id, b.title, 'file', bestf.name, scoref))
            elif tief or (bestf is None and scoref > 0):
                ambiguous.append((b.id, b.title, 'file'))

    print('Proposed attachments (dry-run):')
    for p in proposals:
        print('-', p)
    if ambiguous:
        print('\nAmbiguous or low-confidence candidates:')
        for a in ambiguous:
            print('-', a)
    if not proposals and not ambiguous:
        print('No proposals found.')

if __name__ == '__main__':
    main()
