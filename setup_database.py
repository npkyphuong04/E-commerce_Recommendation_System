"""
Database Setup Script for E-Commerce Recommendation System
This script helps you set up the MySQL database and tables.
"""

import pymysql
from pymysql import Error

def create_database():
    """Create the ecom database if it doesn't exist"""
    try:
        # Connect to MySQL server (without specifying database)
        connection = pymysql.connect(
            host='localhost',
            user='root',
            password='',  # Empty password (default for XAMPP/WAMP)
            charset='utf8mb4'
        )

        cursor = connection.cursor()

        # Create database if it doesn't exist
        cursor.execute("CREATE DATABASE IF NOT EXISTS ecom CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
        print("✅ Database 'ecom' created successfully (or already exists)")

        # Use the database
        cursor.execute("USE ecom")

        # Create signup table
        create_table_query = """
        CREATE TABLE IF NOT EXISTS signup (
            id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(100) NOT NULL UNIQUE,
            email VARCHAR(100) NOT NULL UNIQUE,
            password VARCHAR(255) NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
        """

        cursor.execute(create_table_query)
        print("✅ Table 'signup' created successfully (or already exists)")

        connection.commit()
        cursor.close()
        connection.close()

        print("\n🎉 Database setup completed successfully!")
        print("You can now run your Flask application with: python app.py")
        return True

    except Error as e:
        print(f"❌ Error connecting to MySQL: {e}")
        print("\n🔧 Troubleshooting tips:")
        print("1. Make sure MySQL server is running")
        print("2. Check if the username is 'root' and password is '4444'")
        print("3. If using different credentials, update them in this script and app.py")
        print("4. Try running: mysql -u root -p")
        return False

def test_connection():
    """Test the database connection"""
    try:
        connection = pymysql.connect(
            host='localhost',
            user='root',
            password='',  # Empty password
            database='ecom',
            charset='utf8mb4'
        )

        cursor = connection.cursor()
        cursor.execute("SELECT VERSION()")
        version = cursor.fetchone()
        print(f"✅ Successfully connected to MySQL version: {version[0]}")

        cursor.close()
        connection.close()
        return True

    except Error as e:
        print(f"❌ Connection test failed: {e}")
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("MySQL Database Setup for E-Commerce Recommendation System")
    print("=" * 60)
    print()

    # Create database and tables
    if create_database():
        print()
        # Test the connection
        test_connection()

    print()
    print("=" * 60)

