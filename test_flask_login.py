"""
Flask Login Debug Script - Test login directly through Flask
"""

import sys
sys.path.insert(0, '.')

from app import app, db, Signup, check_password_hash
from flask import session
import pymysql

def test_flask_login(username, password):
    """Test login using Flask app context"""
    print("\n" + "=" * 70)
    print(f"FLASK LOGIN TEST - Username: {username}")
    print("=" * 70)

    with app.app_context():
        # Find user
        user = Signup.query.filter_by(username=username).first()

        if not user:
            print(f"\n❌ User '{username}' not found in database!")
            return False

        print(f"\n✅ User found!")
        print(f"ID: {user.id}")
        print(f"Username: {user.username}")
        print(f"Email: {user.email}")
        print(f"Password Hash: {user.password[:80]}...")

        # Check password
        print(f"\n🔍 Testing password: {password}")
        is_valid = check_password_hash(user.password, password)

        if is_valid:
            print("\n✅✅✅ LOGIN SUCCESSFUL! ✅✅✅")
            print("Password matches! Login should work in the app.")
            return True
        else:
            print("\n❌ LOGIN FAILED!")
            print("Password does not match!")
            print("\nThe password you entered is NOT correct for this username.")
            return False

def test_all_users_with_password(password):
    """Test a password against all users"""
    print("\n" + "=" * 70)
    print(f"TESTING PASSWORD '{password}' AGAINST ALL USERS")
    print("=" * 70)

    with app.app_context():
        users = Signup.query.all()

        matches = []
        for user in users:
            is_valid = check_password_hash(user.password, password)
            status = "✅ MATCH!" if is_valid else "❌ No match"
            print(f"\nUsername: {user.username:20} | {status}")
            if is_valid:
                matches.append(user.username)

        print("\n" + "=" * 70)
        if matches:
            print(f"\n🎉 Password '{password}' matches these users: {', '.join(matches)}")
        else:
            print(f"\n❌ Password '{password}' doesn't match any user!")
        print("=" * 70)

        return matches

def show_all_users():
    """Show all users in database"""
    print("\n" + "=" * 70)
    print("ALL USERS IN DATABASE:")
    print("=" * 70)

    with app.app_context():
        users = Signup.query.all()

        if users:
            for i, user in enumerate(users, 1):
                print(f"\n{i}. Username: {user.username}")
                print(f"   Email: {user.email}")
                print(f"   ID: {user.id}")
        else:
            print("\n⚠️  No users found!")

        print("=" * 70)
        return users

def interactive_test():
    """Interactive testing"""
    print("\n" + "=" * 70)
    print("FLASK LOGIN INTERACTIVE TEST")
    print("=" * 70)

    while True:
        print("\nOptions:")
        print("1. Test login with username and password")
        print("2. Test password against all users")
        print("3. Show all users")
        print("4. Exit")

        choice = input("\nChoice (1-4): ").strip()

        if choice == "1":
            show_all_users()
            username = input("\nEnter username: ").strip()
            password = input("Enter password: ").strip()
            if username and password:
                test_flask_login(username, password)

        elif choice == "2":
            password = input("\nEnter password to test: ").strip()
            if password:
                test_all_users_with_password(password)

        elif choice == "3":
            show_all_users()

        elif choice == "4":
            print("\n👋 Goodbye!")
            break

        else:
            print("\n❌ Invalid choice!")

def check_session_config():
    """Check Flask session configuration"""
    print("\n" + "=" * 70)
    print("FLASK SESSION CONFIGURATION:")
    print("=" * 70)

    print(f"\nSecret Key Set: {'✅ Yes' if app.secret_key else '❌ No'}")
    print(f"Secret Key: {app.secret_key[:20]}... (truncated for security)")
    print(f"Session Type: {app.config.get('SESSION_TYPE', 'default')}")
    print(f"Permanent Session Lifetime: {app.config.get('PERMANENT_SESSION_LIFETIME', 'Not set')}")
    print(f"Database URI Set: {'✅ Yes' if app.config.get('SQLALCHEMY_DATABASE_URI') else '❌ No'}")
    print("=" * 70)

if __name__ == "__main__":
    print("\n🔍 FLASK LOGIN DIAGNOSTIC TOOL")

    # Check session configuration
    check_session_config()

    # Show all users
    show_all_users()

    # Interactive test
    interactive_test()

