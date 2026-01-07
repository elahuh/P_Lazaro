import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'djangoproject.settings')
django.setup()

from myapp.models import Book

count = 0
for b in Book.objects.all():
    if not b.slug:
        b.save()
        print('slugged:', b.title, b.slug)
        count += 1

print(f'Done. Slugs created for {count} books.')
