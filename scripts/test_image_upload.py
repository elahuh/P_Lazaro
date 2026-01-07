import os
import django
from django.core.files.uploadedfile import SimpleUploadedFile

import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'djangoproject.settings')
django.setup()

from myapp.views import BookForm

import base64

# 1x1 transparent PNG
png_b64 = b'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR4nGNgYAAAAAMAASsJTYQAAAAASUVORK5CYII='
png_bytes = base64.b64decode(png_b64)
uploaded = SimpleUploadedFile('cover.png', png_bytes, content_type='image/png')

data = {'title': 'Test', 'author': 'Tester'}
files = {'image': uploaded}
form = BookForm(data, files)
print('Form is_valid():', form.is_valid())
print('Form errors:', form.errors.as_json())
