from django.db import migrations
import datetime

def create_sample_books(apps, schema_editor):
    Book = apps.get_model('myapp', 'Book')
    sample_data = [
        {
            'title': 'Methods for Qualitative Analysis',
            'author': 'Dr. A. Rivera',
            'description': 'A practical guide to qualitative research methods and interview techniques.',
            'published_date': datetime.date(2018,5,10),
            'isbn': '9781234567001'
        },
        {
            'title': 'Data Visualization Principles',
            'author': 'L. Chen',
            'description': 'Foundations and best practices for communicating data clearly and ethically.',
            'published_date': datetime.date(2020,9,2),
            'isbn': '9781234567002'
        },
        {
            'title': 'Designing Human-Centered Studies',
            'author': 'M. Okoye',
            'description': 'Frameworks for creating more inclusive and impactful research designs.',
            'published_date': datetime.date(2019,2,18),
            'isbn': '9781234567003'
        },
        {
            'title': 'Open Science & Reproducibility',
            'author': 'R. Thompson',
            'description': 'Practical steps to make research reproducible and openly accessible.',
            'published_date': datetime.date(2021,11,8),
            'isbn': '9781234567004'
        }
    ]

    for item in sample_data:
        Book.objects.create(**item)


def remove_sample_books(apps, schema_editor):
    Book = apps.get_model('myapp', 'Book')
    isbns = ['9781234567001','9781234567002','9781234567003','9781234567004']
    Book.objects.filter(isbn__in=isbns).delete()

class Migration(migrations.Migration):

    dependencies = [
        ('myapp', '0002_book_file'),
    ]

    operations = [
        migrations.RunPython(create_sample_books, remove_sample_books),
    ]
