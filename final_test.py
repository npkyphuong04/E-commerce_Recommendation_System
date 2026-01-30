"""
FINAL TEST - Kiểm tra toàn diện hệ thống đăng nhập
"""

import sys
sys.path.insert(0, '.')

from app import app, db, Signup, check_password_hash
import pymysql

def final_comprehensive_test():
    """Test toàn diện hệ thống"""
    print("\n" + "=" * 80)
    print("🔍 FINAL COMPREHENSIVE LOGIN TEST")
    print("=" * 80)

    all_passed = True

    # Test 1: Kiểm tra cấu trúc database
    print("\n📋 TEST 1: Kiểm tra cấu trúc database")
    print("-" * 80)
    try:
        connection = pymysql.connect(
            host='localhost',
            user='root',
            password='',
            database='ecom',
            charset='utf8mb4'
        )
        cursor = connection.cursor()
        cursor.execute("DESCRIBE signup")
        columns = cursor.fetchall()

        password_col = [col for col in columns if col[0] == 'password'][0]
        password_type = password_col[1]

        if 'varchar(255)' in password_type.lower():
            print(f"✅ PASS - Cột password có kiểu: {password_type}")
        else:
            print(f"❌ FAIL - Cột password có kiểu: {password_type} (cần varchar(255))")
            all_passed = False

        cursor.close()
        connection.close()
    except Exception as e:
        print(f"❌ FAIL - Lỗi: {e}")
        all_passed = False

    # Test 2: Kiểm tra user kyphuong tồn tại
    print("\n👤 TEST 2: Kiểm tra user kyphuong tồn tại")
    print("-" * 80)
    with app.app_context():
        user = Signup.query.filter_by(username='kyphuong').first()
        if user:
            print(f"✅ PASS - User tìm thấy (ID: {user.id}, Email: {user.email})")
        else:
            print("❌ FAIL - User kyphuong không tồn tại")
            all_passed = False

    # Test 3: Kiểm tra độ dài password hash
    print("\n🔐 TEST 3: Kiểm tra độ dài password hash")
    print("-" * 80)
    with app.app_context():
        user = Signup.query.filter_by(username='kyphuong').first()
        if user:
            pwd_len = len(user.password)
            if pwd_len >= 150:
                print(f"✅ PASS - Password hash có độ dài: {pwd_len} ký tự")
            else:
                print(f"❌ FAIL - Password hash quá ngắn: {pwd_len} ký tự (cần >= 150)")
                all_passed = False

    # Test 4: Test đăng nhập với password 4444
    print("\n🔑 TEST 4: Test đăng nhập với password '4444'")
    print("-" * 80)
    with app.app_context():
        user = Signup.query.filter_by(username='kyphuong').first()
        if user:
            is_valid = check_password_hash(user.password, '4444')
            if is_valid:
                print("✅ PASS - Password '4444' khớp với hash trong database")
            else:
                print("❌ FAIL - Password '4444' KHÔNG khớp với hash trong database")
                all_passed = False

    # Test 5: Test với password sai
    print("\n🚫 TEST 5: Test với password sai (negative test)")
    print("-" * 80)
    with app.app_context():
        user = Signup.query.filter_by(username='kyphuong').first()
        if user:
            is_valid = check_password_hash(user.password, 'wrong_password')
            if not is_valid:
                print("✅ PASS - Password sai được reject đúng")
            else:
                print("❌ FAIL - Password sai lại được chấp nhận (lỗi bảo mật!)")
                all_passed = False

    # Test 6: Kiểm tra model trong app.py
    print("\n📝 TEST 6: Kiểm tra model Signup trong app.py")
    print("-" * 80)
    with app.app_context():
        # Lấy thông tin column từ model
        password_column = Signup.__table__.columns['password']
        col_type = str(password_column.type)

        if '255' in col_type:
            print(f"✅ PASS - Model Signup.password có type: {col_type}")
        else:
            print(f"⚠️  WARNING - Model Signup.password có type: {col_type}")
            print("   (Cần chắc chắn là VARCHAR(255) hoặc String(255))")

    # Kết quả cuối cùng
    print("\n" + "=" * 80)
    if all_passed:
        print("🎉🎉🎉 TẤT CẢ TESTS ĐỀU PASS! 🎉🎉🎉")
        print("=" * 80)
        print("\n✅ Hệ thống đăng nhập hoạt động hoàn hảo!")
        print("\n📋 Thông tin đăng nhập:")
        print("   Username: kyphuong")
        print("   Password: 4444")
        print("\n🚀 Bạn có thể khởi động ứng dụng và đăng nhập ngay!")
        print("\n   Lệnh: python app.py")
        print("   URL:  http://localhost:5000")
    else:
        print("❌❌❌ MỘT SỐ TESTS THẤT BẠI! ❌❌❌")
        print("=" * 80)
        print("\n⚠️  Vui lòng kiểm tra lại các lỗi ở trên.")
        print("\n💡 Bạn có thể chạy lại script fix:")
        print("   python fix_database.py")

    print("=" * 80)

if __name__ == "__main__":
    final_comprehensive_test()

