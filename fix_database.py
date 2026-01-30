"""
Script để sửa cấu trúc database và reset password
"""

import pymysql
from werkzeug.security import generate_password_hash, check_password_hash

def fix_database_and_password():
    """Sửa độ dài cột password và reset password"""
    print("\n" + "=" * 70)
    print("SỬA LỖI DATABASE VÀ RESET PASSWORD")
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

        # Bước 1: Thay đổi độ dài cột password
        print("\n🔧 Bước 1: Tăng độ dài cột password từ VARCHAR(100) lên VARCHAR(255)")
        cursor.execute("ALTER TABLE signup MODIFY COLUMN password VARCHAR(255) NOT NULL")
        connection.commit()
        print("   ✅ Đã cập nhật cấu trúc bảng")

        # Bước 2: Tạo hash mới cho password
        password = "4444"
        new_hash = generate_password_hash(password)
        print(f"\n🔐 Bước 2: Tạo hash mới cho password '{password}'")
        print(f"   Độ dài hash: {len(new_hash)} ký tự")
        print(f"   Hash: {new_hash}")

        # Bước 3: Cập nhật password cho user kyphuong
        print(f"\n💾 Bước 3: Cập nhật password cho user 'kyphuong'")
        cursor.execute(
            "UPDATE signup SET password = %s WHERE username = %s",
            (new_hash, 'kyphuong')
        )
        connection.commit()
        print("   ✅ Đã cập nhật password trong database")

        # Bước 4: Verify password
        print(f"\n✅ Bước 4: Kiểm tra password sau khi cập nhật")
        cursor.execute("SELECT username, password FROM signup WHERE username = 'kyphuong'")
        result = cursor.fetchone()

        if result:
            username, stored_hash = result
            print(f"   Username: {username}")
            print(f"   Độ dài hash trong DB: {len(stored_hash)} ký tự")
            print(f"   Hash trong DB: {stored_hash[:80]}...")

            # Verify
            is_valid = check_password_hash(stored_hash, password)
            print(f"   Verify password: {'✅ THÀNH CÔNG' if is_valid else '❌ THẤT BẠI'}")

            if is_valid:
                print("\n" + "=" * 70)
                print("✅✅✅ ĐÃ SỬA LỖI THÀNH CÔNG! ✅✅✅")
                print("=" * 70)
                print("\nBây giờ bạn có thể đăng nhập với:")
                print("   Username: kyphuong")
                print("   Password: 4444")
                print("=" * 70)
            else:
                print("\n❌ Vẫn còn vấn đề với password verification")

        cursor.close()
        connection.close()

    except Exception as e:
        print(f"\n❌ Lỗi: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    fix_database_and_password()

