import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

print("=== Checking Environment Variables ===")
print(f"BASE_DIR: {Path(__file__).resolve().parent.parent}")
print(f"DB_NAME: '{os.getenv('DB_NAME')}'")
print(f"DB_USER: '{os.getenv('DB_USER')}'")
print(f"DB_PASSWORD: '{os.getenv('DB_PASSWORD')}' (length: {len(os.getenv('DB_PASSWORD', ''))})")
print(f"DB_HOST: '{os.getenv('DB_HOST')}'")
print(f"DB_PORT: '{os.getenv('DB_PORT')}'")
print(f"DOTENV file exists: {Path('.env').exists()}")