"""
Script để debug vấn đề password hashing
"""

import sys
sys.path.insert(0, '.')

from werkzeug.security import generate_password_hash, check_password_hash
from app import app, db, Signup

def debug_password_issue():
    """Debug vấn đề password"""
    print("\n" + "=" * 70)
    print("DEBUG PASSWORD HASHING")
    print("=" * 70)

    # Test 1: Hash và verify ngay lập tức
    password = "4444"
    print(f"\n📝 Test 1: Hash và verify ngay lập tức")
    print(f"   Password: {password}")

    hash1 = generate_password_hash(password)
    print(f"   Hash 1: {hash1[:80]}...")

    result1 = check_password_hash(hash1, password)
    print(f"   Verify: {'✅ PASS' if result1 else '❌ FAIL'}")

    # Test 2: Kiểm tra hash trong database
    print(f"\n📝 Test 2: Kiểm tra hash trong database")

    with app.app_context():
        user = Signup.query.filter_by(username='kyphuong').first()

        if user:
            print(f"   Username: {user.username}")
            print(f"   Password hash trong DB: {user.password[:80]}...")

            result2 = check_password_hash(user.password, password)
            print(f"   Verify với DB hash: {'✅ PASS' if result2 else '❌ FAIL'}")

            # Test 3: So sánh hash
            print(f"\n📝 Test 3: So sánh hai hash")
            print(f"   Hash vừa tạo == Hash trong DB: {hash1 == user.password}")

            # Test 4: Cập nhật trực tiếp và commit
            print(f"\n📝 Test 4: Cập nhật lại password trong database")

            # Tạo hash mới
            new_hash = generate_password_hash("4444")
            print(f"   Hash mới: {new_hash[:80]}...")

            # Cập nhật
            user.password = new_hash
            db.session.commit()
            print(f"   ✅ Đã commit vào database")

            # Refresh và kiểm tra lại
            db.session.refresh(user)
            print(f"   Hash sau khi refresh: {user.password[:80]}...")

            result3 = check_password_hash(user.password, "4444")
            print(f"   Verify lần cuối: {'✅ PASS' if result3 else '❌ FAIL'}")

            if result3:
                print("\n" + "=" * 70)
                print("✅✅✅ VẤN ĐỀ ĐÃ ĐƯỢC GIẢI QUYẾT! ✅✅✅")
                print("=" * 70)
                print("\nBây giờ bạn có thể đăng nhập với:")
                print("   Username: kyphuong")
                print("   Password: 4444")
                print("=" * 70)

if __name__ == "__main__":
    debug_password_issue()

