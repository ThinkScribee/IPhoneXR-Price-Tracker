"""
Upload JSON data to MySQL database
"""
import json
import mysql.connector
from mysql.connector import Error

def upload_json_to_mysql(json_file):
    """Upload JSON data to MySQL"""
    
    # Read JSON file
    print(f"Reading {json_file}...")
    try:
        with open(json_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        print(f"✅ Loaded {len(data)} items from {json_file}")
    except Exception as e:
        print(f"❌ Error reading JSON: {e}")
        return
    
    # Connect to MySQL
    print("\nConnecting to MySQL...")
    try:
        connection = mysql.connector.connect(
            host='localhost',
            user='root',
            password='Jehovah1#.mysql',
            database='ebayproduct'
        )
        cursor = connection.cursor()
        print("✅ Connected to MySQL")
    except Error as e:
        print(f"❌ Connection error: {e}")
        return
    
    # Create table if not exists
    print("\nCreating table if not exists...")
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INT AUTO_INCREMENT PRIMARY KEY,
            title VARCHAR(500),
            link TEXT,
            price VARCHAR(50)
        )
    """)
    connection.commit()
    print("✅ Table ready")
    
    # Insert data
    print(f"\nInserting {len(data)} items...")
    success_count = 0
    error_count = 0
    
    for item in data:
        try:
            cursor.execute("""
                INSERT INTO products (title, link, price) 
                VALUES (%s, %s, %s)
            """, (
                item.get('title', ''),
                item.get('link', ''),
                item.get('price', '')
            ))
            success_count += 1
        except Exception as e:
            error_count += 1
            print(f"⚠️  Error inserting item: {e}")
    
    connection.commit()
    
    # Summary
    print("\n" + "="*50)
    print(f"✅ Successfully inserted: {success_count}")
    print(f"❌ Errors: {error_count}")
    print("="*50)
    
    # Verify
    cursor.execute("SELECT COUNT(*) FROM products")
    total = cursor.fetchone()[0]
    print(f"\n📊 Total products in database: {total}")
    
    # Close connection
    cursor.close()
    connection.close()
    print("\n✅ Done!")

if __name__ == "__main__":
    print("="*50)
    print("Upload JSON to MySQL")
    print("="*50)
    
    # Upload only ebay.json
    print("\nUploading ebay.json...")
    upload_json_to_mysql('ebay.json')
