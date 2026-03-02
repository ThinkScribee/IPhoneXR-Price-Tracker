"""
Automated price tracker that runs scrapers and sends Discord notifications
"""
import subprocess
import mysql.connector
from mysql.connector import Error
from discord_notifier import DiscordNotifier
from datetime import datetime
import time
from tracker_config import (
    DISCORD_WEBHOOK_URL,
    PRICE_DROP_THRESHOLD,
    DB_CONFIG,
    SCRAPER_TIMEOUT,
    SCRAPER_DELAY
)

class PriceTracker:
    """Automated price tracking system"""
    
    def __init__(self, webhook_url):
        """
        Initialize price tracker
        
        Args:
            webhook_url: Discord webhook URL for notifications
        """
        self.notifier = DiscordNotifier(webhook_url)
        self.connection = None
        self.cursor = None
    
    def connect_database(self):
        """Connect to MySQL database"""
        try:
            self.connection = mysql.connector.connect(**DB_CONFIG)
            self.cursor = self.connection.cursor()
            return True
        except Error as e:
            print(f"Database connection error: {e}")
            return False
    
    def get_price_changes(self):
        """
        Get all price changes from the last scrape
        
        Returns:
            List of tuples: (product_id, title, old_price, new_price, source, link)
        """
        query = """
            SELECT 
                p.id,
                p.title,
                ph1.price as old_price,
                ph2.price as new_price,
                p.source,
                p.link
            FROM products p
            JOIN price_history ph1 ON p.id = ph1.product_id
            JOIN price_history ph2 ON p.id = ph2.product_id
            WHERE ph1.scraped_at < ph2.scraped_at
            AND ph1.id = (
                SELECT MAX(id) FROM price_history 
                WHERE product_id = p.id 
                AND id < ph2.id
            )
            AND ph2.id = (
                SELECT MAX(id) FROM price_history 
                WHERE product_id = p.id
            )
            AND ph1.price != ph2.price
        """
        
        try:
            self.cursor.execute(query)
            return self.cursor.fetchall()
        except Error as e:
            print(f"Error fetching price changes: {e}")
            return []
    
    def get_statistics(self):
        """
        Get current statistics
        
        Returns:
            Dictionary with statistics
        """
        stats = {
            'total_products': 0,
            'price_changes': 0,
            'avg_price_jiji': None,
            'avg_price_ebay': None
        }
        
        try:
            # Total products
            self.cursor.execute("SELECT COUNT(*) FROM products")
            stats['total_products'] = self.cursor.fetchone()[0]
            
            # Average JiJi price
            self.cursor.execute(
                "SELECT AVG(price) FROM products WHERE source = 'JiJi'"
            )
            result = self.cursor.fetchone()[0]
            stats['avg_price_jiji'] = float(result) if result else None
            
            # Average eBay price
            self.cursor.execute(
                "SELECT AVG(price) FROM products WHERE source = 'eBay'"
            )
            result = self.cursor.fetchone()[0]
            stats['avg_price_ebay'] = float(result) if result else None
            
        except Error as e:
            print(f"Error fetching statistics: {e}")
        
        return stats
    
    def run_scrapers(self):
        """
        Run both JiJi and eBay scrapers
        
        Returns:
            Boolean indicating success
        """
        print(f"\n[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Starting scrapers...")
        
        try:
            # Run JiJi spider
            print("Running JiJi spider...")
            result_jiji = subprocess.run(
                ['scrapy', 'crawl', 'JiJiSpider'],
                capture_output=True,
                text=True,
                timeout=SCRAPER_TIMEOUT
            )
            
            if result_jiji.returncode != 0:
                print(f"JiJi spider failed: {result_jiji.stderr}")
                return False
            
            print("JiJi spider completed")
            
            # Wait a bit between scrapers
            time.sleep(SCRAPER_DELAY)
            
            # Run eBay spider
            print("Running eBay spider...")
            result_ebay = subprocess.run(
                ['scrapy', 'crawl', 'ebay_spider'],
                capture_output=True,
                text=True,
                timeout=SCRAPER_TIMEOUT
            )
            
            if result_ebay.returncode != 0:
                print(f"eBay spider failed: {result_ebay.stderr}")
                return False
            
            print("eBay spider completed")
            return True
            
        except subprocess.TimeoutExpired:
            print("Scraper timeout - took too long")
            return False
        except Exception as e:
            print(f"Error running scrapers: {e}")
            return False
    
    def process_price_changes(self, price_changes):
        """
        Process price changes and send notifications
        
        Args:
            price_changes: List of price change tuples
        """
        significant_drops = 0
        
        for change in price_changes:
            product_id, title, old_price, new_price, source, link = change
            old_price = float(old_price)
            new_price = float(new_price)
            
            price_diff = new_price - old_price
            
            # Send notification for significant price drops
            if price_diff <= -PRICE_DROP_THRESHOLD:
                self.notifier.send_price_alert(
                    title, old_price, new_price, source, link
                )
                significant_drops += 1
                print(f"Alert sent: {title} - ${old_price:.2f} -> ${new_price:.2f}")
        
        return significant_drops
    
    def run(self):
        """
        Main execution method
        Run scrapers, check for price changes, send notifications
        """
        print("=" * 70)
        print("AUTOMATED PRICE TRACKER")
        print("=" * 70)
        print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print()
        
        # Connect to database
        if not self.connect_database():
            print("Failed to connect to database")
            return False
        
        # Get statistics before scraping
        stats_before = self.get_statistics()
        print(f"Products before scraping: {stats_before['total_products']}")
        
        # Run scrapers
        if not self.run_scrapers():
            print("Scraping failed")
            self.notifier.send_message(
                "Automated price tracking failed - scrapers encountered errors",
                "Error Alert"
            )
            return False
        
        print("\nScraping completed successfully")
        
        # Get price changes
        price_changes = self.get_price_changes()
        print(f"Price changes detected: {len(price_changes)}")
        
        # Process and send alerts for significant changes
        if price_changes:
            significant_drops = self.process_price_changes(price_changes)
            print(f"Significant price drops: {significant_drops}")
        
        # Get updated statistics
        stats_after = self.get_statistics()
        stats_after['price_changes'] = len(price_changes)
        
        # Send summary
        self.notifier.send_summary(
            stats_after['total_products'],
            stats_after['price_changes'],
            stats_after['avg_price_jiji'],
            stats_after['avg_price_ebay']
        )
        
        print("\nSummary sent to Discord")
        print("=" * 70)
        print(f"Completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        # Cleanup
        if self.cursor:
            self.cursor.close()
        if self.connection:
            self.connection.close()
        
        return True

if __name__ == "__main__":
    # Check if webhook URL is configured
    if DISCORD_WEBHOOK_URL == "YOUR_DISCORD_WEBHOOK_URL_HERE":
        print("ERROR: Please configure your Discord webhook URL")
        print("\nHow to get a Discord webhook URL:")
        print("1. Go to your Discord server")
        print("2. Server Settings > Integrations > Webhooks")
        print("3. Click 'New Webhook'")
        print("4. Copy the webhook URL")
        print("5. Paste it in this script (DISCORD_WEBHOOK_URL variable)")
        exit(1)
    
    # Run the tracker
    tracker = PriceTracker(DISCORD_WEBHOOK_URL)
    tracker.run()
