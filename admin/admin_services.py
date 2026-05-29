from database.mysql_db import get_mysql_connection
from database.mongo_db import log_activity, add_notification 

# ----------------------------
# Add Student
# ----------------------------
def add_student(name, email, password, roll_no, department, semester, phone, address):
    conn = get_mysql_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO users (name, email, password, role) VALUES (%s, %s, %s, 'STUDENT')",
            (name, email, password) 
        )
        user_id = cursor.lastrowid
        cursor.execute(
            "INSERT INTO students (student_id, roll_no, department, semester, phone, address) VALUES (%s,%s,%s,%s,%s,%s)",
            (user_id, roll_no, department, semester, phone, address)
        )
        conn.commit()

        # Hybrid Logic
        log_activity(user_id, "STUDENT_REGISTRATION", f"Admin registered student: {name} ({roll_no})")
        add_notification(user_id, f"Welcome {name}! Your student account has been created successfully.")
        
        return True, "Student added successfully."
    except Exception as e:
        conn.rollback()
        return False, str(e)
    finally:
        conn.close()

# ----------------------------
# Add Teacher
# ----------------------------
def add_teacher(name, email, password, department, designation, phone):
    conn = get_mysql_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO users (name, email, password, role) VALUES (%s, %s, %s, 'TEACHER')",
            (name, email, password)
        )
        user_id = cursor.lastrowid
        cursor.execute(
            "INSERT INTO teachers (teacher_id, department, designation, phone) VALUES (%s, %s, %s, %s)",
            (user_id, department, designation, phone)
        )
        conn.commit()

        # Hybrid Logic
        log_activity(user_id, "TEACHER_REGISTRATION", f"Admin registered teacher: {name}")
        add_notification(user_id, f"Hello Prof. {name}, your teacher portal access is now active.")

        return True, "Teacher added successfully."
    except Exception as e:
        conn.rollback()
        return False, str(e)
    finally:
        conn.close()

# ----------------------------
# Add Course
# ----------------------------
def add_course(course_code, course_name, credit_hours, department):
    conn = get_mysql_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO courses (course_code, course_name, credit_hours, department) VALUES (%s,%s,%s,%s)",
            (course_code, course_name, credit_hours, department)
        )
        conn.commit()

        # System-level log (using 0 or 1 for system/admin user)
        log_activity(0, "COURSE_CREATED", f"New course added: {course_code}")

        return True, "Course added successfully."
    except Exception as e:
        conn.rollback()
        return False, str(e)
    finally:
        conn.close()

# ----------------------------
# NEW: Enroll Student in Course (Linking Step)
# ----------------------------
def enroll_student(student_id, course_id):
    """Links a Student to a Course in the enrollment table"""
    conn = get_mysql_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO enrollments (student_id, course_id) VALUES (%s, %s)",
            (student_id, course_id)
        )
        conn.commit()

        # Hybrid Logic: Notify student of enrollment
        log_activity(student_id, "COURSE_ENROLLMENT", f"Enrolled in Course ID: {course_id}")
        add_notification(student_id, f"You have been enrolled in Course ID: {course_id}.")

        return True, "Student enrolled successfully."
    except Exception as e:
        conn.rollback()
        return False, str(e)
    finally:
        conn.close()

# ----------------------------
# Assign Teacher to Course (Linking Step)
# ----------------------------
def assign_teacher(course_id, teacher_id):
    conn = get_mysql_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO course_teachers (course_id, teacher_id) VALUES (%s,%s)",
            (course_id, teacher_id)
        )
        conn.commit()

        log_activity(teacher_id, "COURSE_ASSIGNMENT", f"Teacher assigned to Course ID: {course_id}")
        add_notification(teacher_id, f"You have been assigned as instructor for Course ID: {course_id}")

        return True, "Teacher assigned successfully."
    except Exception as e:
        conn.rollback()
        return False, str(e)
    finally:
        conn.close()

# ----------------------------
# View Functions (Read-only)
# ----------------------------
def view_students():
    conn = get_mysql_connection()
    cursor = conn.cursor(dictionary=True)
    query = """
        SELECT u.user_id, u.name, u.email, s.roll_no, s.department, s.semester, s.phone, s.address
        FROM users u
        JOIN students s ON u.user_id = s.student_id
    """
    cursor.execute(query)
    students = cursor.fetchall()
    conn.close()
    return students

def view_teachers():
    conn = get_mysql_connection()
    cursor = conn.cursor(dictionary=True)
    query = """
        SELECT u.user_id, u.name, u.email, t.department, t.designation, t.phone
        FROM users u
        JOIN teachers t ON u.user_id = t.teacher_id
    """
    cursor.execute(query)
    teachers = cursor.fetchall()
    conn.close()
    return teachers

def view_courses():
    conn = get_mysql_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM courses")
    courses = cursor.fetchall()
    conn.close()
    return courses