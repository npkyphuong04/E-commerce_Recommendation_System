"""
Script để kiểm tra và sửa password cho tất cả users trong database
"""

import pymysql
from werkzeug.security import generate_password_hash, check_password_hash

def fix_all_users_passwords():
    """Kiểm tra và hiển thị thông tin về tất cả users"""
    print("\n" + "=" * 70)
    print("KIỂM TRA TẤT CẢ USERS TRONG DATABASE")
    print("=" * 70)

    try:
        connection = pymysql.connect(
            host='localhost',
            user='root',
            password='',
            database='ecom',
            charset='utf8mb4'
        )

        cursor = connection.cursor()

        # Lấy tất cả users
        cursor.execute("SELECT id, username, email, LENGTH(password) as pwd_len, password FROM signup")
        users = cursor.fetchall()

        print(f"\n📋 Tìm thấy {len(users)} users:")
        print("-" * 70)

        for user_id, username, email, pwd_len, password_hash in users:
            print(f"\n{user_id}. Username: {username}")
            print(f"   Email: {email}")
            print(f"   Password length: {pwd_len} ký tự")

            # Kiểm tra xem password có bị cắt không (< 150 ký tự thì có thể bị cắt)
            if pwd_len < 150:
                print(f"   ⚠️  Password có thể bị cắt ngắn (< 150 ký tự)")
                print(f"   💡 Nếu không đăng nhập được, hãy reset password")

        print("\n" + "=" * 70)
        print("ℹ️  LƯU Ý:")
        print("=" * 70)
        print("Nếu bạn không thể đăng nhập với bất kỳ tài khoản nào,")
        print("vui lòng chạy script này để reset password:")
        print("")
        print("   python reset_password.py")
        print("")
        print("Hoặc liên hệ admin để được hỗ trợ.")
        print("=" * 70)

        cursor.close()
        connection.close()

    except Exception as e:
        print(f"\n❌ Lỗi: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    fix_all_users_passwords()

