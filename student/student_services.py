from database.mysql_db import get_mysql_connection
from database.mongo_db import get_mongo_db, log_activity # Added MongoDB imports

# ----------------------------
# Notifications (NEW - MongoDB)
# ----------------------------
def get_student_notifications(user_id):
    """Fetch all notifications for a student from MongoDB"""
    try:
        db = get_mongo_db()
        # Query using 'student_id' as defined in your validation schema
        notifications = list(db.notifications.find({"student_id": int(user_id)}).sort("created_at", -1))
        return notifications
    except Exception as e:
        print(f"Error fetching notifications: {e}")
        return []

# ----------------------------
# Courses
# ----------------------------
def get_registered_courses(student_id):
    conn = get_mysql_connection()
    cursor = conn.cursor(dictionary=True)
    query = """
        SELECT c.course_code, c.course_name, c.credit_hours, c.department
        FROM courses c
        JOIN enrollments e ON c.course_id = e.course_id
        WHERE e.student_id = %s
    """
    cursor.execute(query, (student_id,))
    courses = cursor.fetchall()
    conn.close()
    return courses

# ----------------------------
# Attendance
# ----------------------------
def get_attendance(student_id):
    conn = get_mysql_connection()
    cursor = conn.cursor(dictionary=True)
    query = """
        SELECT c.course_code, c.course_name, a.attendance_date, a.status
        FROM attendance a
        JOIN courses c ON a.course_id = c.course_id
        WHERE a.student_id = %s
        ORDER BY a.attendance_date DESC
    """
    cursor.execute(query, (student_id,))
    attendance = cursor.fetchall()
    conn.close()
    return attendance

# ----------------------------
# Marks
# ----------------------------
def get_marks(student_id):
    conn = get_mysql_connection()
    cursor = conn.cursor(dictionary=True)
    query = """
        SELECT c.course_code, c.course_name, m.mid_marks, m.final_marks, m.total_marks
        FROM marks m
        JOIN courses c ON m.course_id = c.course_id
        WHERE m.student_id = %s
    """
    cursor.execute(query, (student_id,))
    marks = cursor.fetchall()
    conn.close()
    return marks

# ----------------------------
# Edit Profile
# ----------------------------
def get_student_profile(student_id):
    conn = get_mysql_connection()
    cursor = conn.cursor(dictionary=True)
    query = """
        SELECT u.name, u.email, s.roll_no, s.department, s.semester, s.phone, s.address
        FROM users u
        JOIN students s ON u.user_id = s.student_id
        WHERE u.user_id = %s
    """
    cursor.execute(query, (student_id,))
    profile = cursor.fetchone()
    conn.close()
    return profile

def update_student_profile(student_id, name, email, phone, address):
    conn = get_mysql_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("UPDATE users SET name=%s, email=%s WHERE user_id=%s", (name, email, student_id))
        cursor.execute("UPDATE students SET phone=%s, address=%s WHERE student_id=%s", (phone, address, student_id))
        conn.commit()
        
        # --- HYBRID LOGIC: MONGODB ---
        log_activity(student_id, "PROFILE_UPDATE", "Student updated their own contact information.")
        
        return True, "Profile updated successfully."
    except Exception as e:
        conn.rollback()
        return False, str(e)
    finally:
        conn.close()

# ----------------------------
# Change Password
# ----------------------------
def change_student_password(student_id, old_password, new_password):
    conn = get_mysql_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT password FROM users WHERE user_id=%s", (student_id,))
        result = cursor.fetchone()
        
        if not result or result['password'] != old_password:
            return False, "Old password is incorrect."

        cursor.execute("UPDATE users SET password=%s WHERE user_id=%s", (new_password, student_id))
        conn.commit()
        
        # --- HYBRID LOGIC: MONGODB ---
        log_activity(student_id, "PASSWORD_CHANGE", "Student successfully changed their account password.")
        
        return True, "Password changed successfully."
    except Exception as e:
        conn.rollback()
        return False, str(e)
    finally:
        conn.close()