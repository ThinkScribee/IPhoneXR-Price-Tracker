import re
import os
from datetime import datetime
from itemadapter import ItemAdapter
from scrapy.exceptions import DropItem
import mysql.connector
from mysql.connector import Error
from db_config import DB_CONFIG


class EbayjumiascraperPipeline:
    """Clean and validate scraped items - Keep only title, link, price"""

    def process_item(self, item, spider):
        adapter = ItemAdapter(item)

        # 1. Clean title and link
        title = adapter.get("title", "").strip()
        link = adapter.get("link", "").strip()

        if not title or not link:
            raise DropItem(f"Missing title or link in {item}")

        # 2. Price Processing
        price_raw = adapter.get("price")
        if not price_raw:
            raise DropItem(f"Missing price in {item}")

        # Extract numeric value
        price_numeric_str = "".join(re.findall(
            r"[\d.]", price_raw.replace(',', '')))

        try:
            price_float = float(price_numeric_str)
        except ValueError:
            raise DropItem(f"Invalid price format: {price_raw}")

        # 3. Currency Conversion Logic
        if "EUR" in price_raw or "€" in price_raw:
            price_float *= 1.18
        elif "AU" in price_raw or "A$" in price_raw:
            price_float *= 0.65  # AUD to USD
        elif "GBP" in price_raw or "£" in price_raw:
            price_float *= 1.27
        elif "₦" in price_raw or "NGN" in price_raw:
            price_float /= 1390  # NGN to USD

        # 4. Range Filtering & Validation
        if price_float < 100 or price_float > 700:
            raise DropItem(f"Price {price_float} out of range (100-700)")

        # 5. Replace price with converted USD value (formatted)
        adapter["price"] = f"$ {round(price_float, 2)}"

        # 6. Remove all other fields - keep only title, link, price
        all_fields = list(adapter.field_names())
        for field in all_fields:
            if field not in ['title', 'link', 'price']:
                try:
                    del adapter[field]
                except:
                    pass

        return item


class SaveToMySQLPipeline:
    """Save items to MySQL database with price tracking"""

    def __init__(self):
        self.connection = None
        self.cursor = None

    def open_spider(self, spider):
        """Initialize database connection when spider opens"""
        try:
            self.connection = mysql.connector.connect(**DB_CONFIG)
            self.cursor = self.connection.cursor()

            # Products table with source field
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS products (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    title VARCHAR(500) NOT NULL,
                    link TEXT NOT NULL,
                    price DECIMAL(10,2) NOT NULL,
                    source VARCHAR(50) NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                    INDEX idx_source (source),
                    INDEX idx_price (price),
                    UNIQUE KEY unique_link (link(255))
                )
            """)

            # Price history table
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS price_history (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    product_id INT NOT NULL,
                    price DECIMAL(10,2) NOT NULL,
                    scraped_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE,
                    INDEX idx_product_date (product_id, scraped_at)
                )
            """)

            self.connection.commit()
            spider.logger.info("MySQL database initialized successfully")

        except Error as e:
            spider.logger.error(f"Error connecting to MySQL: {e}")
            raise

    def process_item(self, item, spider):
        """Save item to database with price tracking"""
        try:
            adapter = ItemAdapter(item)
            
            title = adapter.get("title")
            link = adapter.get("link")
            price_str = adapter.get("price")
            
            # Extract numeric price
            price = float(price_str.replace('$', '').replace(',', '').strip())
            
            # Determine source from spider name
            source = 'JiJi' if 'jiji' in spider.name.lower() else 'eBay'
            
            # Check if product exists
            self.cursor.execute(
                "SELECT id, price FROM products WHERE link = %s",
                (link,)
            )
            existing = self.cursor.fetchone()
            
            if existing:
                # Product exists - update price and add to history
                product_id, old_price = existing
                
                if float(old_price) != price:
                    # Price changed - update product and add to history
                    self.cursor.execute("""
                        UPDATE products 
                        SET price = %s, updated_at = CURRENT_TIMESTAMP 
                        WHERE id = %s
                    """, (price, product_id))
                    
                    self.cursor.execute("""
                        INSERT INTO price_history (product_id, price)
                        VALUES (%s, %s)
                    """, (product_id, price))
                    
                    spider.logger.info(f"Price updated: {title} - ${old_price} -> ${price}")
            else:
                # New product - insert and add to history
                self.cursor.execute("""
                    INSERT INTO products (title, link, price, source)
                    VALUES (%s, %s, %s, %s)
                """, (title, link, price, source))
                
                product_id = self.cursor.lastrowid
                
                self.cursor.execute("""
                    INSERT INTO price_history (product_id, price)
                    VALUES (%s, %s)
                """, (product_id, price))
                
                spider.logger.debug(f"New product saved: {title}")

            self.connection.commit()

        except Error as e:
            spider.logger.error(f"Error saving item to MySQL: {e}")
            self.connection.rollback()

        return item

    def close_spider(self, spider):
        """Close database connection when spider closes"""
        if self.cursor:
            self.cursor.close()
        if self.connection:
            self.connection.close()
        spider.logger.info("MySQL connection closed")


class DuplicatesPipeline:
    """Remove duplicate items based on link"""

    def __init__(self):
        self.links_seen = set()

    def process_item(self, item, spider):
        adapter = ItemAdapter(item)
        link = adapter.get('link')

        if link in self.links_seen:
            raise DropItem(f"Duplicate item found: {link}")
        else:
            self.links_seen.add(link)
            return item
