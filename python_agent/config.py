import os
from dotenv import load_dotenv

load_dotenv()

# Database
DATABASE_URL = os.getenv('DATABASE_URL', 'postgresql://user:password@localhost:5432/sabertooth')

# API Keys
UPWORK_API_KEY = os.getenv('UPWORK_API_KEY')
UPWORK_CLIENT_ID = os.getenv('UPWORK_CLIENT_ID')
UPWORK_CLIENT_SECRET = os.getenv('UPWORK_CLIENT_SECRET')

FIVERR_API_KEY = os.getenv('FIVERR_API_KEY')
FIVERR_API_SECRET = os.getenv('FIVERR_API_SECRET')

HACKERONE_USERNAME = os.getenv('HACKERONE_USERNAME')
HACKERONE_API_TOKEN = os.getenv('HACKERONE_API_TOKEN')

# Scraper Configuration
SCRAPER_KEYWORDS = [
    'security audit',
    'penetration testing',
    'vulnerability assessment',
    'code review',
    'bug bounty',
    'cybersecurity',
    'ethical hacking',
    'security testing',
    'web application security',
    'api security'
]

SCRAPER_INTERVAL_MINUTES = int(os.getenv('SCRAPER_INTERVAL_MINUTES', '30'))
SCRAPER_TIMEOUT_SECONDS = int(os.getenv('SCRAPER_TIMEOUT_SECONDS', '60'))
MAX_RETRIES = int(os.getenv('MAX_RETRIES', '3'))
RETRY_DELAY_SECONDS = int(os.getenv('RETRY_DELAY_SECONDS', '5'))

# Server Configuration
NODE_PORT = int(os.getenv('NODE_PORT', 3000))
PYTHON_PORT = int(os.getenv('PYTHON_PORT', 5000))
ENVIRONMENT = os.getenv('ENVIRONMENT', 'development')
DEBUG = ENVIRONMENT == 'development'
