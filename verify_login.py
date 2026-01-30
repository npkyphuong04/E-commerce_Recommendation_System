"""
Script để verify mật khẩu đã được cập nhật đúng chưa
"""

import sys
sys.path.insert(0, '.')

from app import app, db, Signup, check_password_hash

def verify_login():
    """Verify login cho kyphuong với mật khẩu 4444"""
    print("\n" + "=" * 70)
    print("KIỂM TRA ĐĂNG NHẬP - Username: kyphuong, Password: 4444")
    print("=" * 70)

    with app.app_context():
        user = Signup.query.filter_by(username='kyphuong').first()

        if not user:
            print("\n❌ User không tìm thấy!")
            return False

        print(f"\n✅ User tìm thấy:")
        print(f"   Username: {user.username}")
        print(f"   Email: {user.email}")
        print(f"   ID: {user.id}")

        # Test password
        password = "4444"
        print(f"\n🔍 Đang kiểm tra mật khẩu: {password}")

        is_valid = check_password_hash(user.password, password)

        if is_valid:
            print("\n✅✅✅ ĐĂNG NHẬP THÀNH CÔNG! ✅✅✅")
            print("=" * 70)
            print("\nBây giờ bạn có thể đăng nhập vào ứng dụng với:")
            print(f"   Username: kyphuong")
            print(f"   Password: 4444")
            print("=" * 70)
            return True
        else:
            print("\n❌ ĐĂNG NHẬP THẤT BẠI!")
            print("Mật khẩu không khớp!")
            return False

if __name__ == "__main__":
    verify_login()

