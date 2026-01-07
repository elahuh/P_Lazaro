import os
import requests
from django.core.management.base import BaseCommand
from django.core.files.base import ContentFile
from django.utils.dateparse import parse_date
from myapp.models import Book

SEARCH_KEYWORDS = [
    'research methods',
    'data visualization',
    'reproducibility',
    'open science'
]

OL_SEARCH_URL = 'https://openlibrary.org/search.json'
OL_WORK_URL = 'https://openlibrary.org'
COV_URL = 'https://covers.openlibrary.org/b/id/{cover_id}-L.jpg'

class Command(BaseCommand):
    help = 'Import a few research-related items from Open Library'

    def add_arguments(self, parser):
        parser.add_argument('--limit', type=int, default=4, help='Maximum number of items to import')

    def handle(self, *args, **options):
        limit = options['limit']
        imported = 0
        seen = set()

        for kw in SEARCH_KEYWORDS:
            if imported >= limit:
                break
            params = {'q': kw, 'has_fulltext': 'false'}
            try:
                r = requests.get(OL_SEARCH_URL, params=params, timeout=10)
                r.raise_for_status()
                data = r.json()
            except Exception as e:
                self.stderr.write(f'Search failed for "{kw}": {e}')
                continue

            for doc in data.get('docs', []):
                if imported >= limit:
                    break
                title = doc.get('title')
                if not title:
                    continue
                key = (title, tuple(doc.get('author_name', [])[:1]))
                if key in seen:
                    continue
                seen.add(key)

                author = ', '.join(doc.get('author_name', [])) if doc.get('author_name') else 'Unknown'
                desc = doc.get('first_sentence') or doc.get('subtitle') or doc.get('text', [''])[0:1]
                if isinstance(desc, list):
                    desc = desc[0] if desc else ''
                published_year = doc.get('first_publish_year')
                pub_date = None
                if published_year:
                    try:
                        pub_date = f"{published_year}-01-01"
                    except Exception:
                        pub_date = None

                isbn_list = doc.get('isbn') or []
                isbn = isbn_list[0] if isbn_list else ''

                # Check for existing book by title and author (simple heuristic)
                existing = None
                first_author = doc.get('author_name', [None])[0]
                if first_author:
                    existing = Book.objects.filter(title__iexact=title, author__icontains=first_author).first()
                if existing:
                    book = existing
                    updated = False
                    ol_key = doc.get('key')
                    if ol_key and not book.external_url:
                        book.external_url = OL_WORK_URL + ol_key
                        updated = True
                    if isbn and not book.isbn:
                        book.isbn = isbn
                        updated = True
                    if desc and not book.description:
                        book.description = desc
                        updated = True
                    if pub_date and not book.published_date:
                        book.published_date = parse_date(pub_date)
                        updated = True
                    # Try to fetch cover image if missing
                    cover_id = doc.get('cover_i')
                    if cover_id and not book.image:
                        try:
                            cov = requests.get(COV_URL.format(cover_id=cover_id), timeout=10)
                            cov.raise_for_status()
                            name = os.path.basename(cov.url)
                            book.image.save(name, ContentFile(cov.content), save=False)
                            updated = True
                        except Exception as e:
                            self.stderr.write(f'Could not download cover for {title}: {e}')
                    if updated:
                        book.save()
                        self.stdout.write(self.style.SUCCESS(f'Updated: {title}'))
                    else:
                        self.stdout.write(f'Skipped (exists): {title}')
                else:
                    # Create new Book entry
                    book = Book(title=title, author=author, description=(desc or ''), isbn=(isbn or ''))
                    # external URL back to Open Library (if available)
                    ol_key = doc.get('key')
                    if ol_key:
                        # key can be like '/works/OL12345W' or '/books/OL12345M'
                        book.external_url = OL_WORK_URL + ol_key

                    # Try to fetch cover image
                    cover_id = doc.get('cover_i')
                    if cover_id:
                        try:
                            cov = requests.get(COV_URL.format(cover_id=cover_id), timeout=10)
                            cov.raise_for_status()
                            name = os.path.basename(cov.url)
                            book.image.save(name, ContentFile(cov.content), save=False)
                        except Exception as e:
                            self.stderr.write(f'Could not download cover for {title}: {e}')

                    book.save()
                imported += 1
                self.stdout.write(self.style.SUCCESS(f'Imported: {title} by {author}'))

                if imported >= limit:
                    break

        self.stdout.write(self.style.SUCCESS(f'Done. Imported {imported} items.'))
