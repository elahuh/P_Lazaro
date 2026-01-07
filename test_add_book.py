import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'djangoproject.settings')
django.setup()

from django.test import Client

c = Client()
# attempt to create a simple book
resp = c.post('/book/new/', {
    'title': 'Test Add From Script',
    'author': 'Unit Tester',
    'description': 'Created by test script',
}, follow=True)
print('Status code:', resp.status_code)
print('Redirect chain:', resp.redirect_chain)
print('Final URL:', resp.request.get('PATH_INFO'))
print('Contains errors?')
print(resp.content.decode('utf-8')[:1000])
