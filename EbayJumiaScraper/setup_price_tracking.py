"""
Setup database schema for price tracking system
This script creates the necessary tables for tracking price changes over time
"""
import mysql.connector
from mysql.connector import Error

def setup_database():
    """
    Create database tables for price tracking
    
    Tables created:
    1. products - Main product information
    2. price_history - Historical price data for tracking changes
    """
    
    print("Connecting to MySQL database...")
    
    try:
        connection = mysql.connector.connect(
            host='localhost',
            user='root',
            password='Jehovah1#.mysql',
            database='jijiproducts'
        )
        
        cursor = connection.cursor()
        print("Connected successfully\n")
        
        # Drop existing tables to start fresh
        print("Dropping existing tables if they exist...")
        cursor.execute("DROP TABLE IF EXISTS price_history")
        cursor.execute("DROP TABLE IF EXISTS products")
        print("Old tables dropped\n")
        
        # Create products table
        print("Creating products table...")
        cursor.execute("""
            CREATE TABLE products (
                id INT AUTO_INCREMENT PRIMARY KEY,
                title VARCHAR(500) NOT NULL,
                link TEXT NOT NULL,
                source VARCHAR(50) NOT NULL,
                first_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                UNIQUE KEY unique_link (link(255))
            )
        """)
        print("Products table created")
        
        # Create price_history table
        print("Creating price_history table...")
        cursor.execute("""
            CREATE TABLE price_history (
                id INT AUTO_INCREMENT PRIMARY KEY,
                product_id INT NOT NULL,
                price DECIMAL(10,2) NOT NULL,
                scraped_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE,
                INDEX idx_product_date (product_id, scraped_at),
                INDEX idx_scraped_at (scraped_at)
            )
        """)
        print("Price history table created")
        
        connection.commit()
        
        # Verify tables
        print("\nVerifying tables...")
        cursor.execute("SHOW TABLES")
        tables = cursor.fetchall()
        
        print("Tables in database:")
        for table in tables:
            print(f"  - {table[0]}")
        
        cursor.close()
        connection.close()
        
        print("\nDatabase setup completed successfully")
        return True
        
    except Error as e:
        print(f"Error: {e}")
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("PRICE TRACKING DATABASE SETUP")
    print("=" * 60)
    print()
    
    success = setup_database()
    
    if success:
        print("\nNext steps:")
        print("1. Run: python import_existing_data.py")
        print("2. Run your scrapers to start tracking prices")
        print("3. Run: streamlit run price_tracker_dashboard.py")
