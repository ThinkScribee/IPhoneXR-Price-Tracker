"""
Configuration file for automated price tracker
Edit these settings to customize your price tracking
"""

# Discord Webhook URL
# Get this from: Discord Server > Settings > Integrations > Webhooks
DISCORD_WEBHOOK_URL = "https://discord.com/api/webhooks/1478092057129259169/quAWZHkC5anM10syxbsd--CbIwB7_mcO0OmlilwqsEzTbPFxPJzchEwiNo1q0kRaz55O"

# Price alert threshold (in USD)
# You'll get notified if price drops by this amount or more
PRICE_DROP_THRESHOLD = 10.0

# Database configuration
# For local development, use localhost
# For production (GitHub Actions), use Railway cloud database
DB_CONFIG = {
    'host': 'localhost',  # Change to Railway host for production
    'user': 'root',
    'password': 'Jehovah1#.mysql',  # Change to Railway password for production
    'database': 'price_comparison',  # Change to 'railway' for production
    'port': 3306
}

# Production database (Railway) - uncomment and fill when ready
# DB_CONFIG = {
#     'host': 'YOUR_RAILWAY_HOST.railway.app',
#     'user': 'root',
#     'password': 'YOUR_RAILWAY_PASSWORD',
#     'database': 'railway',
#     'port': 3306
# }

# Scraper timeout (seconds)
SCRAPER_TIMEOUT = 600

# Delay between running scrapers (seconds)
SCRAPER_DELAY = 5
