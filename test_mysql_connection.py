"""
MySQL Connection Test Script
This script helps you test different MySQL connection configurations
"""

import pymysql
from pymysql import Error
import getpass

def test_connection_with_credentials(host, user, password, database=None):
    """Test MySQL connection with given credentials"""
    try:
        if database:
            connection = pymysql.connect(
                host=host,
                user=user,
                password=password,
                database=database,
                charset='utf8mb4'
            )
            print(f"✅ Successfully connected to {database} database!")
        else:
            connection = pymysql.connect(
                host=host,
                user=user,
                password=password,
                charset='utf8mb4'
            )
            print(f"✅ Successfully connected to MySQL server!")

        cursor = connection.cursor()
        cursor.execute("SELECT VERSION()")
        version = cursor.fetchone()
        print(f"   MySQL version: {version[0]}")

        if not database:
            # List all databases
            cursor.execute("SHOW DATABASES")
            databases = cursor.fetchall()
            print(f"   Available databases: {[db[0] for db in databases]}")

        cursor.close()
        connection.close()
        return True

    except Error as e:
        print(f"❌ Connection failed: {e}")
        return False

def interactive_test():
    """Interactive connection testing"""
    print("=" * 70)
    print("MySQL Connection Test - Interactive Mode")
    print("=" * 70)
    print()

    host = input("Enter MySQL host [localhost]: ").strip() or "localhost"
    user = input("Enter MySQL username [root]: ").strip() or "root"

    # Try with empty password first
    print("\n--- Testing with empty password ---")
    if test_connection_with_credentials(host, user, ""):
        password = ""
        print("\n✅ Empty password works!")
    else:
        print("\n--- Empty password didn't work, please enter password ---")
        password = getpass.getpass("Enter MySQL password: ")

        if not test_connection_with_credentials(host, user, password):
            print("\n❌ Connection failed. Please check your credentials.")
            return None

    print("\n--- Testing 'ecom' database connection ---")
    test_connection_with_credentials(host, user, password, "ecom")

    return {
        'host': host,
        'user': user,
        'password': password
    }

def quick_test():
    """Quick test with common configurations"""
    print("=" * 70)
    print("MySQL Connection Test - Quick Mode")
    print("=" * 70)
    print()

    configs = [
        ("localhost", "root", ""),
        ("localhost", "root", "root"),
        ("localhost", "root", "4444"),
        ("127.0.0.1", "root", ""),
    ]

    for i, (host, user, password) in enumerate(configs, 1):
        print(f"\n[Test {i}] Testing: {user}@{host} with password: {'(empty)' if not password else '****'}")
        if test_connection_with_credentials(host, user, password):
            print(f"\n🎉 This configuration works!")
            print(f"\nUpdate your config.py with:")
            print(f"'host': '{host}'")
            print(f"'user': '{user}'")
            print(f"'password': '{password}'")
            return

    print("\n❌ None of the common configurations worked.")
    print("Please run interactive mode to enter your credentials manually.")

if __name__ == "__main__":
    print("Choose test mode:")
    print("1. Quick test (try common configurations)")
    print("2. Interactive test (enter your credentials)")
    print()

    choice = input("Enter choice [1 or 2]: ").strip()

    if choice == "2":
        credentials = interactive_test()
        if credentials:
            print("\n" + "=" * 70)
            print("✅ Connection successful!")
            print("Update your config.py with these credentials:")
            print("=" * 70)
            print(f"MYSQL_CONFIG = {{")
            print(f"    'host': '{credentials['host']}',")
            print(f"    'user': '{credentials['user']}',")
            print(f"    'password': '{credentials['password']}',")
            print(f"    'database': 'ecom',")
            print(f"    'charset': 'utf8mb4'")
            print(f"}}")
    else:
        quick_test()

    print("\n" + "=" * 70)

