"""
Script để reset mật khẩu cho tài khoản kyphuong về 4444
"""

import sys
sys.path.insert(0, '.')

from app import app, db, Signup, generate_password_hash

def fix_kyphuong_password():
    """Reset password cho tài khoản kyphuong về 4444"""
    print("\n" + "=" * 70)
    print("FIXING PASSWORD FOR USER: kyphuong")
    print("=" * 70)

    with app.app_context():
        # Tìm user kyphuong
        user = Signup.query.filter_by(username='kyphuong').first()

        if not user:
            print("\n❌ User 'kyphuong' không tìm thấy trong database!")
            return False

        print(f"\n✅ Tìm thấy user:")
        print(f"   Username: {user.username}")
        print(f"   Email: {user.email}")
        print(f"   ID: {user.id}")

        # Hash password mới
        new_password = "4444"
        hashed_password = generate_password_hash(new_password)

        print(f"\n🔄 Đang cập nhật mật khẩu...")
        print(f"   Mật khẩu mới: {new_password}")
        print(f"   Password hash mới: {hashed_password[:80]}...")

        # Cập nhật password
        user.password = hashed_password
        db.session.commit()

        print("\n✅✅✅ ĐÃ CẬP NHẬT MẬT KHẨU THÀNH CÔNG! ✅✅✅")
        print("=" * 70)
        print(f"\nBây giờ bạn có thể đăng nhập với:")
        print(f"   Username: kyphuong")
        print(f"   Password: 4444")
        print("=" * 70)

        return True

if __name__ == "__main__":
    fix_kyphuong_password()

