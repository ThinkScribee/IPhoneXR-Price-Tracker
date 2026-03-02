"""
Send Discord summary from GitHub Actions
Reads from MySQL database and sends summary to Discord
"""
import os
import mysql.connector
from discord_notifier import DiscordNotifier
from datetime import datetime
from db_config import DB_CONFIG

def get_statistics():
    """Get statistics from database"""
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        cursor = connection.cursor()
        
        stats = {}
        
        # Total products
        cursor.execute("SELECT COUNT(*) FROM products")
        stats['total'] = cursor.fetchone()[0]
        
        # JiJi products
        cursor.execute("SELECT COUNT(*) FROM products WHERE source = 'JiJi'")
        stats['jiji_count'] = cursor.fetchone()[0]
        
        # eBay products
        cursor.execute("SELECT COUNT(*) FROM products WHERE source = 'eBay'")
        stats['ebay_count'] = cursor.fetchone()[0]
        
        # Average JiJi price
        cursor.execute("SELECT AVG(price) FROM products WHERE source = 'JiJi'")
        result = cursor.fetchone()[0]
        stats['avg_jiji'] = float(result) if result else None
        
        # Average eBay price
        cursor.execute("SELECT AVG(price) FROM products WHERE source = 'eBay'")
        result = cursor.fetchone()[0]
        stats['avg_ebay'] = float(result) if result else None
        
        # Recent price changes
        cursor.execute("""
            SELECT COUNT(*) FROM price_history 
            WHERE scraped_at >= DATE_SUB(NOW(), INTERVAL 1 DAY)
        """)
        stats['recent_changes'] = cursor.fetchone()[0]
        
        cursor.close()
        connection.close()
        
        return stats
        
    except Exception as e:
        print(f"Error getting statistics: {e}")
        return None

def main():
    """Main execution"""
    print("Fetching statistics from database...")
    
    stats = get_statistics()
    
    if not stats:
        print("Failed to get statistics")
        return
    
    print(f"Total products: {stats['total']}")
    print(f"JiJi: {stats['jiji_count']}, eBay: {stats['ebay_count']}")
    
    # Get Discord webhook
    webhook_url = os.getenv('DISCORD_WEBHOOK')
    
    if not webhook_url:
        print("ERROR: DISCORD_WEBHOOK environment variable not set")
        return
    
    # Send notification
    notifier = DiscordNotifier(webhook_url)
    
    notifier.send_summary(
        total_products=stats['total'],
        price_changes=stats['recent_changes'],
        avg_price_jiji=stats['avg_jiji'],
        avg_price_ebay=stats['avg_ebay']
    )
    
    print("Discord notification sent successfully")

if __name__ == "__main__":
    main()
