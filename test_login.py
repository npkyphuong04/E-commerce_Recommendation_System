"""
Test script to check login issue and verify password hashing
"""

import pymysql
from werkzeug.security import generate_password_hash, check_password_hash

def test_database_connection():
    """Test database connection and check users"""
    try:
        connection = pymysql.connect(
            host='localhost',
            user='root',
            password='',
            database='ecom',
            charset='utf8mb4'
        )

        cursor = connection.cursor()

        # Check all users
        cursor.execute("SELECT id, username, email, password FROM signup")
        users = cursor.fetchall()

        print("=" * 70)
        print("USERS IN DATABASE:")
        print("=" * 70)

        if users:
            for user in users:
                user_id, username, email, hashed_password = user
                print(f"\nID: {user_id}")
                print(f"Username: {username}")
                print(f"Email: {email}")
                print(f"Password Hash: {hashed_password[:50]}..." if len(hashed_password) > 50 else f"Password Hash: {hashed_password}")
                print(f"Hash Method: {'Werkzeug' if hashed_password.startswith('scrypt:') or hashed_password.startswith('pbkdf2:') else 'Unknown'}")
        else:
            print("\n⚠️  No users found in database!")
            print("Please register an account first.")

        cursor.close()
        connection.close()

        print("\n" + "=" * 70)
        return users

    except Exception as e:
        print(f"❌ Error: {e}")
        return None

def test_password_hashing():
    """Test password hashing and verification"""
    print("\n" + "=" * 70)
    print("PASSWORD HASHING TEST:")
    print("=" * 70)

    test_password = "test123"

    # Test hashing
    hashed1 = generate_password_hash(test_password)
    hashed2 = generate_password_hash(test_password)

    print(f"\nOriginal password: {test_password}")
    print(f"Hash 1: {hashed1[:80]}...")
    print(f"Hash 2: {hashed2[:80]}...")
    print(f"\nHashes are different (expected): {hashed1 != hashed2}")

    # Test verification
    result1 = check_password_hash(hashed1, test_password)
    result2 = check_password_hash(hashed1, "wrong_password")

    print(f"\nVerify correct password: {result1} ✅" if result1 else f"\nVerify correct password: {result1} ❌")
    print(f"Verify wrong password: {result2} ❌" if not result2 else f"Verify wrong password: {result2} ✅")

    print("=" * 70)

def test_user_login(username, password):
    """Test login for a specific user"""
    try:
        connection = pymysql.connect(
            host='localhost',
            user='root',
            password='',
            database='ecom',
            charset='utf8mb4'
        )

        cursor = connection.cursor()
        cursor.execute("SELECT id, username, password FROM signup WHERE username = %s", (username,))
        user = cursor.fetchone()

        print("\n" + "=" * 70)
        print(f"LOGIN TEST FOR USER: {username}")
        print("=" * 70)

        if user:
            user_id, db_username, db_password_hash = user
            print(f"\n✅ User found in database")
            print(f"User ID: {user_id}")
            print(f"Username: {db_username}")
            print(f"Password Hash: {db_password_hash[:80]}...")

            # Test password verification
            is_valid = check_password_hash(db_password_hash, password)

            print(f"\nPassword entered: {password}")
            print(f"Password verification result: {is_valid}")

            if is_valid:
                print("\n✅ LOGIN SUCCESSFUL!")
                print("Password matches! Login should work.")
            else:
                print("\n❌ LOGIN FAILED!")
                print("Password does not match!")
                print("\nPossible issues:")
                print("1. Wrong password entered")
                print("2. Password was not hashed correctly during registration")
                print("3. Hash format mismatch")

                # Try to check if it's a plain password
                if db_password_hash == password:
                    print("\n⚠️  WARNING: Password is stored as plain text!")
                    print("This is a security issue. Passwords should be hashed.")
        else:
            print(f"\n❌ User '{username}' not found in database!")
            print("Please check the username and try again.")

        cursor.close()
        connection.close()

        print("=" * 70)

    except Exception as e:
        print(f"❌ Error during login test: {e}")

def fix_plain_text_passwords():
    """Fix passwords that are stored as plain text"""
    try:
        connection = pymysql.connect(
            host='localhost',
            user='root',
            password='',
            database='ecom',
            charset='utf8mb4'
        )

        cursor = connection.cursor()
        cursor.execute("SELECT id, username, password FROM signup")
        users = cursor.fetchall()

        print("\n" + "=" * 70)
        print("FIXING PLAIN TEXT PASSWORDS (if any):")
        print("=" * 70)

        fixed_count = 0
        for user_id, username, password_hash in users:
            # Check if password is not hashed (doesn't start with scrypt: or pbkdf2:)
            if not (password_hash.startswith('scrypt:') or password_hash.startswith('pbkdf2:')):
                print(f"\n⚠️  User '{username}' has unhashed password!")

                # This would re-hash the password, but we can't do this safely
                # because we don't know if the stored value is the actual password
                print("   Cannot auto-fix - User needs to register again or reset password")

        if fixed_count == 0:
            print("\n✅ All passwords are properly hashed!")

        cursor.close()
        connection.close()

        print("=" * 70)

    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    print("\n🔍 MySQL LOGIN DIAGNOSTIC TOOL\n")

    # Step 1: Test password hashing mechanism
    test_password_hashing()

    # Step 2: Check database users
    users = test_database_connection()

    # Step 3: Check for plain text passwords
    if users:
        fix_plain_text_passwords()

    # Step 4: Interactive login test
    print("\n" + "=" * 70)
    print("INTERACTIVE LOGIN TEST:")
    print("=" * 70)

    username = input("\nEnter username to test: ").strip()
    if username:
        password = input("Enter password: ").strip()
        if password:
            test_user_login(username, password)
    else:
        print("\nSkipping interactive test...")

    print("\n" + "=" * 70)
    print("DIAGNOSTIC COMPLETE")
    print("=" * 70)
    print("\nIf login still fails after this test shows success,")
    print("the issue might be with Flask session configuration.")
    print("=" * 70)

