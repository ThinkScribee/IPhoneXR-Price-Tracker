"""
Database configuration that works for both local and production
Uses environment variables for production (GitHub Actions)
"""
import os

def get_db_config():
    """
    Get database configuration based on environment
    
    Returns:
        dict: Database connection parameters
    """
    
    # Check if running in production (GitHub Actions)
    if os.getenv('RAILWAY_ENVIRONMENT'):
        # Production: Use Railway cloud database
        return {
            'host': os.getenv('MYSQLHOST'),
            'port': int(os.getenv('MYSQLPORT', 3306)),
            'user': os.getenv('MYSQLUSER'),
            'password': os.getenv('MYSQLPASSWORD'),
            'database': os.getenv('MYSQLDATABASE', 'railway')
        }
    else:
        # Local development: Use localhost
        return {
            'host': 'localhost',
            'port': 3306,
            'user': 'root',
            'password': 'Jehovah1#.mysql',
            'database': 'price_comparison'
        }

# Export for easy import
DB_CONFIG = get_db_config()
