"""
Password Reset Script
Use this script if you forgot your password or want to change it
"""

import pymysql
from werkzeug.security import generate_password_hash
import getpass

def list_users():
    """List all users in database"""
    try:
        connection = pymysql.connect(
            host='localhost',
            user='root',
            password='',
            database='ecom',
            charset='utf8mb4'
        )

        cursor = connection.cursor()
        cursor.execute("SELECT id, username, email FROM signup")
        users = cursor.fetchall()

        print("\n" + "=" * 70)
        print("USERS IN DATABASE:")
        print("=" * 70)

        if users:
            for user_id, username, email in users:
                print(f"\nID: {user_id}")
                print(f"Username: {username}")
                print(f"Email: {email}")
        else:
            print("\n⚠️  No users found in database!")

        cursor.close()
        connection.close()

        print("=" * 70)
        return users

    except Exception as e:
        print(f"❌ Error: {e}")
        return None

def reset_password(username, new_password):
    """Reset password for a user"""
    try:
        connection = pymysql.connect(
            host='localhost',
            user='root',
            password='',
            database='ecom',
            charset='utf8mb4'
        )

        cursor = connection.cursor()

        # Check if user exists
        cursor.execute("SELECT id, username FROM signup WHERE username = %s", (username,))
        user = cursor.fetchone()

        if not user:
            print(f"\n❌ User '{username}' not found!")
            cursor.close()
            connection.close()
            return False

        # Hash new password
        hashed_password = generate_password_hash(new_password)

        # Update password
        cursor.execute(
            "UPDATE signup SET password = %s WHERE username = %s",
            (hashed_password, username)
        )

        connection.commit()

        print("\n" + "=" * 70)
        print("✅ PASSWORD RESET SUCCESSFUL!")
        print("=" * 70)
        print(f"\nUsername: {username}")
        print(f"New Password: {new_password}")
        print("\nYou can now login with this new password!")
        print("=" * 70)

        cursor.close()
        connection.close()

        return True

    except Exception as e:
        print(f"\n❌ Error resetting password: {e}")
        return False

def delete_user(username):
    """Delete a user from database"""
    try:
        connection = pymysql.connect(
            host='localhost',
            user='root',
            password='',
            database='ecom',
            charset='utf8mb4'
        )

        cursor = connection.cursor()

        # Check if user exists
        cursor.execute("SELECT id FROM signup WHERE username = %s", (username,))
        user = cursor.fetchone()

        if not user:
            print(f"\n❌ User '{username}' not found!")
            cursor.close()
            connection.close()
            return False

        # Delete user
        cursor.execute("DELETE FROM signup WHERE username = %s", (username,))
        connection.commit()

        print(f"\n✅ User '{username}' has been deleted!")

        cursor.close()
        connection.close()

        return True

    except Exception as e:
        print(f"\n❌ Error deleting user: {e}")
        return False

if __name__ == "__main__":
    print("\n" + "=" * 70)
    print("PASSWORD RESET & USER MANAGEMENT TOOL")
    print("=" * 70)

    while True:
        print("\nOptions:")
        print("1. List all users")
        print("2. Reset password for a user")
        print("3. Delete a user")
        print("4. Exit")

        choice = input("\nEnter your choice (1-4): ").strip()

        if choice == "1":
            list_users()

        elif choice == "2":
            users = list_users()
            if users:
                username = input("\nEnter username to reset password: ").strip()
                if username:
                    new_password = getpass.getpass("Enter new password: ")
                    confirm_password = getpass.getpass("Confirm new password: ")

                    if new_password == confirm_password:
                        if len(new_password) >= 4:
                            reset_password(username, new_password)
                        else:
                            print("\n❌ Password must be at least 4 characters long!")
                    else:
                        print("\n❌ Passwords do not match!")

        elif choice == "3":
            users = list_users()
            if users:
                username = input("\nEnter username to delete: ").strip()
                if username:
                    confirm = input(f"Are you sure you want to delete user '{username}'? (yes/no): ").strip().lower()
                    if confirm == 'yes':
                        delete_user(username)
                    else:
                        print("\n❌ Deletion cancelled!")

        elif choice == "4":
            print("\n👋 Goodbye!")
            break

        else:
            print("\n❌ Invalid choice! Please enter 1-4.")

    print("\n" + "=" * 70)

