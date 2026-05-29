from database.mysql_db import get_mysql_connection
from database.mongo_db import get_mongo_db

def test_mysql():
    print("🔹 Testing MySQL connection...")

    try:
        conn = get_mysql_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT DATABASE();")
        db_name = cursor.fetchone()

        cursor.execute("SELECT COUNT(*) FROM users;")
        user_count = cursor.fetchone()

        conn.close()

        print("✅ MySQL Connected Successfully")
        print("   Database:", db_name[0])
        print("   Total Users:", user_count[0])

    except Exception as e:
        print("❌ MySQL Connection Failed")
        print("   Error:", e)

def test_mongodb():
    print("\n🔹 Testing MongoDB connection...")

    try:
        db = get_mongo_db()

        collections = db.list_collection_names()
        users_count = db.users.count_documents({})

        print("✅ MongoDB Connected Successfully")
        print("   Database: UniversityPortalDB")
        print("   Collections:", collections)
        print("   Total Users:", users_count)

    except Exception as e:
        print("❌ MongoDB Connection Failed")
        print("   Error:", e)

if __name__ == "__main__":
    test_mysql()
    test_mongodb()
