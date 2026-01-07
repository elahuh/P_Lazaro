import os
import sys
sys.path.insert(0, os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'djangoproject.settings')
import django
from django.db import connections
from django.db.utils import OperationalError

django.setup()

print('Testing default database connection...')
try:
    c = connections['default']
    c.ensure_connection()
    print('SUCCESS: Connected to default database using ENGINE:', c.settings_dict.get('ENGINE'))
except OperationalError as e:
    print('FAIL: Could not connect to database:', e)
except Exception as e:
    print('ERROR:', e)
