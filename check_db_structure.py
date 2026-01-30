"""
Script để kiểm tra cấu trúc database và độ dài password hash
"""

import pymysql

def check_database_structure():
    """Kiểm tra cấu trúc bảng signup"""
    print("\n" + "=" * 70)
    print("KIỂM TRA CẤU TRÚC DATABASE")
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

        # Lấy cấu trúc bảng
        cursor.execute("DESCRIBE signup")
        columns = cursor.fetchall()

        print("\n📋 Cấu trúc bảng 'signup':")
        print("-" * 70)
        for col in columns:
            print(f"   {col[0]:15} | {col[1]:20} | Null: {col[2]:5} | Key: {col[3]:3}")

        # Lấy độ dài thực tế của password hash
        cursor.execute("SELECT username, LENGTH(password) as pwd_length, password FROM signup WHERE username = 'kyphuong'")
        result = cursor.fetchone()

        if result:
            username, pwd_length, password_hash = result
            print(f"\n📏 Thông tin password của user '{username}':")
            print(f"   Độ dài password trong DB: {pwd_length} ký tự")
            print(f"   Password hash: {password_hash[:80]}...")
            print(f"   Password hash đầy đủ có {len(password_hash)} ký tự")

            if pwd_length < len(password_hash):
                print(f"\n⚠️  CẢNH BÁO: Password bị cắt ngắn!")
                print(f"   Độ dài trong DB: {pwd_length}")
                print(f"   Độ dài thực tế: {len(password_hash)}")

        # Test với hash mới
        from werkzeug.security import generate_password_hash
        test_hash = generate_password_hash("4444")
        print(f"\n📏 Độ dài hash mới tạo cho password '4444': {len(test_hash)} ký tự")
        print(f"   Hash: {test_hash}")

        cursor.close()
        connection.close()

    except Exception as e:
        print(f"\n❌ Lỗi: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    check_database_structure()

