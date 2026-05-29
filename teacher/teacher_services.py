from database.mysql_db import get_mysql_connection
from database.mongo_db import log_activity, add_notification # Import MongoDB helpers

# ----------------------------
# Get Courses Assigned to Teacher
# ----------------------------
def get_teacher_courses(teacher_id):
    conn = get_mysql_connection()
    cursor = conn.cursor(dictionary=True)
    query = """
        SELECT c.course_id, c.course_code, c.course_name, c.credit_hours, c.department
        FROM courses c
        JOIN course_teachers ct ON c.course_id = ct.course_id
        WHERE ct.teacher_id = %s
    """
    cursor.execute(query, (teacher_id,))
    courses = cursor.fetchall()
    conn.close()
    return courses

# ----------------------------
# Get Students in a Course
# ----------------------------
def get_course_students(course_id):
    conn = get_mysql_connection()
    cursor = conn.cursor(dictionary=True)
    query = """
        SELECT s.student_id, s.roll_no, u.name, u.email
        FROM enrollments e
        JOIN students s ON e.student_id = s.student_id
        JOIN users u ON s.student_id = u.user_id
        WHERE e.course_id = %s
    """
    cursor.execute(query, (course_id,))
    students = cursor.fetchall()
    conn.close()
    return students

# ----------------------------
# Mark Attendance (Hybrid)
# ----------------------------
def mark_attendance(student_id, course_id, status, attendance_date):
    conn = get_mysql_connection()
    cursor = conn.cursor()
    try:
        # Note: Ensure column name is 'attendance_date' in your MySQL table
        cursor.execute("""
            INSERT INTO attendance (student_id, course_id, attendance_date, status)
            VALUES (%s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE status=%s
        """, (student_id, course_id, attendance_date, status, status))
        conn.commit()

        # --- HYBRID LOGIC: MONGODB ---
        # Log every attendance action
        log_activity(student_id, "ATTENDANCE_RECORDED", f"Course: {course_id}, Status: {status} on {attendance_date}")
        
        # Notify student ONLY if they are marked Absent
        if status == "Absent":
            add_notification(student_id, f"Alert: You were marked Absent for Course ID {course_id} on {attendance_date}.")

        return True, "Attendance marked successfully."
    except Exception as e:
        conn.rollback()
        return False, str(e)
    finally:
        conn.close()

# ----------------------------
# Upload/Update Marks (Hybrid)
# ----------------------------
def upload_marks(student_id, course_id, mid_marks, final_marks):
    conn = get_mysql_connection()
    cursor = conn.cursor()
    try:
        # Using ON DUPLICATE KEY UPDATE allows teachers to correct marks later
        cursor.execute("""
            INSERT INTO marks (student_id, course_id, mid_marks, final_marks)
            VALUES (%s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE mid_marks=%s, final_marks=%s
        """, (student_id, course_id, mid_marks, final_marks, mid_marks, final_marks))
        conn.commit()

        # --- HYBRID LOGIC: MONGODB ---
        log_activity(student_id, "MARKS_UPDATED", f"Mid: {mid_marks}, Final: {final_marks} for Course: {course_id}")
        add_notification(student_id, f"Results Out: Your marks for Course ID {course_id} have been updated (Mid: {mid_marks}, Final: {final_marks}).")

        return True, "Marks updated successfully."
    except Exception as e:
        conn.rollback()
        return False, str(e)
    finally:
        conn.close()

# ----------------------------
# Teacher Profile & Password
# ----------------------------
def get_teacher_profile(teacher_id):
    conn = get_mysql_connection()
    cursor = conn.cursor(dictionary=True)
    query = """
        SELECT u.name, u.email, t.department, t.designation, t.phone
        FROM users u
        JOIN teachers t ON u.user_id = t.teacher_id
        WHERE u.user_id = %s
    """
    cursor.execute(query, (teacher_id,))
    profile = cursor.fetchone()
    conn.close()
    return profile

def update_teacher_profile(teacher_id, name, email, phone):
    conn = get_mysql_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("UPDATE users SET name=%s, email=%s WHERE user_id=%s", (name, email, teacher_id))
        cursor.execute("UPDATE teachers SET phone=%s WHERE teacher_id=%s", (phone, teacher_id))
        conn.commit()
        
        log_activity(teacher_id, "PROFILE_UPDATE", "Teacher updated personal contact info.")
        return True, "Profile updated successfully."
    except Exception as e:
        conn.rollback()
        return False, str(e)
    finally:
        conn.close()

def change_teacher_password(teacher_id, old_password, new_password):
    conn = get_mysql_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT password FROM users WHERE user_id=%s", (teacher_id,))
        result = cursor.fetchone()
        if not result or result['password'] != old_password:
            return False, "Old password incorrect."

        cursor.execute("UPDATE users SET password=%s WHERE user_id=%s", (new_password, teacher_id))
        conn.commit()
        
        log_activity(teacher_id, "PASSWORD_CHANGE", "Security: Password updated.")
        return True, "Password changed successfully."
    except Exception as e:
        conn.rollback()
        return False, str(e)
    finally:
        conn.close()