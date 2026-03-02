"""
Merge jijiproducts and ebayproduct databases into one unified database
with proper price tracking structure
"""
import mysql.connector
from mysql.connector import Error

def merge_databases():
    """
    Merge two separate databases into one unified database
    
    Source databases:
    - jijiproducts (JiJi marketplace data)
    - ebayproduct (eBay marketplace data)
    
    Target database:
    - price_comparison (unified database with source field)
    """
    
    print("Connecting to MySQL...")
    
    try:
        connection = mysql.connector.connect(
            host='localhost',
            user='root',
            password='Jehovah1#.mysql'
        )
        
        cursor = connection.cursor()
        print("Connected successfully\n")
        
        # Step 1: Create new unified database
        print("Step 1: Creating unified database 'price_comparison'...")
        cursor.execute("DROP DATABASE IF EXISTS price_comparison")
        cursor.execute("CREATE DATABASE price_comparison")
        cursor.execute("USE price_comparison")
        print("Database created\n")
        
        # Step 2: Create products table with source field
        print("Step 2: Creating products table...")
        cursor.execute("""
            CREATE TABLE products (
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
        print("Products table created\n")
        
        # Step 3: Create price_history table
        print("Step 3: Creating price_history table...")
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
        print("Price history table created\n")
        
        # Step 4: Import data from jijiproducts
        print("Step 4: Importing data from jijiproducts...")
        try:
            cursor.execute("USE jijiproducts")
            cursor.execute("SELECT title, link, price FROM products")
            jiji_data = cursor.fetchall()
            
            cursor.execute("USE price_comparison")
            
            jiji_count = 0
            for row in jiji_data:
                title, link, price_str = row
                
                # Extract numeric price
                try:
                    price = float(price_str.replace('$', '').replace(',', '').strip())
                except:
                    continue
                
                try:
                    cursor.execute("""
                        INSERT INTO products (title, link, price, source)
                        VALUES (%s, %s, %s, %s)
                    """, (title, link, price, 'JiJi'))
                    
                    # Add to price history
                    product_id = cursor.lastrowid
                    cursor.execute("""
                        INSERT INTO price_history (product_id, price)
                        VALUES (%s, %s)
                    """, (product_id, price))
                    
                    jiji_count += 1
                except Error as e:
                    if e.errno != 1062:  # Ignore duplicate key errors
                        print(f"  Warning: {e}")
            
            connection.commit()
            print(f"Imported {jiji_count} products from JiJi\n")
            
        except Error as e:
            print(f"Warning: Could not import from jijiproducts - {e}\n")
        
        # Step 5: Import data from ebayproduct
        print("Step 5: Importing data from ebayproduct...")
        try:
            cursor.execute("USE ebayproduct")
            cursor.execute("SELECT title, link, price FROM products")
            ebay_data = cursor.fetchall()
            
            cursor.execute("USE price_comparison")
            
            ebay_count = 0
            for row in ebay_data:
                title, link, price_str = row
                
                # Extract numeric price
                try:
                    price = float(price_str.replace('$', '').replace(',', '').strip())
                except:
                    continue
                
                try:
                    cursor.execute("""
                        INSERT INTO products (title, link, price, source)
                        VALUES (%s, %s, %s, %s)
                    """, (title, link, price, 'eBay'))
                    
                    # Add to price history
                    product_id = cursor.lastrowid
                    cursor.execute("""
                        INSERT INTO price_history (product_id, price)
                        VALUES (%s, %s)
                    """, (product_id, price))
                    
                    ebay_count += 1
                except Error as e:
                    if e.errno != 1062:  # Ignore duplicate key errors
                        print(f"  Warning: {e}")
            
            connection.commit()
            print(f"Imported {ebay_count} products from eBay\n")
            
        except Error as e:
            print(f"Warning: Could not import from ebayproduct - {e}\n")
        
        # Step 6: Verify the merge
        print("Step 6: Verifying merged database...")
        cursor.execute("USE price_comparison")
        
        cursor.execute("SELECT COUNT(*) FROM products")
        total_products = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM products WHERE source = 'JiJi'")
        jiji_total = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM products WHERE source = 'eBay'")
        ebay_total = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM price_history")
        total_history = cursor.fetchone()[0]
        
        print("Verification Results:")
        print(f"  Total products: {total_products}")
        print(f"  JiJi products: {jiji_total}")
        print(f"  eBay products: {ebay_total}")
        print(f"  Price history records: {total_history}")
        print()
        
        # Step 7: Show sample data
        print("Step 7: Sample data from merged database...")
        cursor.execute("""
            SELECT id, title, price, source 
            FROM products 
            ORDER BY id 
            LIMIT 5
        """)
        
        print("\nFirst 5 products:")
        print(f"{'ID':<5} {'Source':<10} {'Price':<10} {'Title':<50}")
        print("-" * 75)
        
        for row in cursor.fetchall():
            product_id, title, price, source = row
            title_short = title[:47] + "..." if len(title) > 50 else title
            print(f"{product_id:<5} {source:<10} ${price:<9.2f} {title_short}")
        
        cursor.close()
        connection.close()
        
        print("\n" + "=" * 75)
        print("DATABASE MERGE COMPLETED SUCCESSFULLY")
        print("=" * 75)
        print("\nNew unified database: price_comparison")
        print("Old databases (jijiproducts, ebayproduct) are still intact")
        print("\nNext steps:")
        print("1. Update your pipeline to use 'price_comparison' database")
        print("2. Update admin panel to use 'price_comparison' database")
        print("3. Run: streamlit run admin_panel.py")
        
        return True
        
    except Error as e:
        print(f"Error: {e}")
        return False

if __name__ == "__main__":
    print("=" * 75)
    print("MERGE DATABASES: jijiproducts + ebayproduct -> price_comparison")
    print("=" * 75)
    print()
    
    confirm = input("This will create a new 'price_comparison' database. Continue? (yes/no): ")
    
    if confirm.lower() == 'yes':
        print()
        merge_databases()
    else:
        print("Operation cancelled")
