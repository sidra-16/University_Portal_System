import tkinter as tk
from tkinter import messagebox, ttk, Toplevel
from datetime import date
# Ensure these imports match your project structure
from teacher.teacher_services import (
    get_teacher_courses,
    get_course_students,
    mark_attendance,
    upload_marks
)

COLORS = {
    "bg": "#f4f7f6",
    "sidebar": "#2c3e50",
    "accent": "#3498db",
    "text_dark": "#2c3e50",
    "text_light": "#ffffff",
    "success": "#27ae60",
    "danger": "#e74c3c"
}

FONTS = {
    "title": ("Segoe UI", 16, "bold"),
    "header": ("Segoe UI", 12, "bold"),
    "body": ("Segoe UI", 10),
    "button": ("Segoe UI", 10, "bold")
}

def teacher_dashboard(user):
    root = tk.Tk()
    root.title(f"Teacher Portal | {user['name']}")
    root.geometry("950x650")
    root.configure(bg=COLORS["bg"])

    def create_nav_btn(parent, text, command, color=COLORS["accent"]):
        btn = tk.Button(
            parent, text=text, command=command,
            bg=color, fg=COLORS["text_light"], font=FONTS["button"],
            relief="flat", width=22, pady=10, cursor="hand2"
        )
        return btn

    def get_selected_course():
        courses = get_teacher_courses(user["user_id"])
        if not courses:
            messagebox.showwarning("No Courses", "No courses assigned to you.")
            return None
        
        course_win = Toplevel(root)
        course_win.title("Select Course")
        course_win.geometry("400x250")
        course_win.grab_set()
        
        tk.Label(course_win, text="Select Course:", font=FONTS["header"]).pack(pady=10)
        course_options = [f"{c['course_id']}: {c['course_code']} - {c['course_name']}" for c in courses]
        dropdown = ttk.Combobox(course_win, values=course_options, state="readonly", width=40)
        dropdown.pack(pady=10)
        if course_options: dropdown.current(0)

        result = {"id": None, "full_name": ""}
        def confirm():
            val = dropdown.get()
            if val:
                result["id"] = int(val.split(":")[0])
                result["full_name"] = val
                course_win.destroy()
        
        tk.Button(course_win, text="Continue", command=confirm, bg=COLORS["success"], fg="white").pack(pady=20)
        root.wait_window(course_win)
        return result if result["id"] else None

    # ----------------------------
    # 1. FIXED: View Courses
    # ----------------------------
    def view_courses_gui():
        courses = get_teacher_courses(user["user_id"])
        if not courses:
            messagebox.showinfo("Courses", "No courses found.")
            return
        
        win = Toplevel(root)
        win.title("My Assigned Courses")
        win.geometry("700x400")
        
        cols = ("ID", "Code", "Name", "Department")
        tree = ttk.Treeview(win, columns=cols, show="headings")
        for col in cols:
            tree.heading(col, text=col)
            tree.column(col, anchor="center")
        
        for c in courses:
            tree.insert("", tk.END, values=(c['course_id'], c['course_code'], c['course_name'], c['department']))
        
        tree.pack(fill="both", expand=True, padx=20, pady=20)

    # ----------------------------
    # 2. FIXED: Attendance with Date
    # ----------------------------
    def mark_attendance_gui():
        selection = get_selected_course()
        if not selection: return
        
        students = get_course_students(selection["id"])
        win = Toplevel(root)
        win.title("Mark Attendance")
        win.geometry("500x600")

        # Date Input Section
        date_frame = tk.Frame(win, bg=COLORS["accent"], pady=10)
        date_frame.pack(fill="x")
        tk.Label(date_frame, text="Date (YYYY-MM-DD):", bg=COLORS["accent"], fg="white").pack(side="left", padx=10)
        date_entry = tk.Entry(date_frame)
        date_entry.insert(0, str(date.today()))
        date_entry.pack(side="left", padx=10)

        canvas = tk.Canvas(win)
        scroll_y = tk.Scrollbar(win, orient="vertical", command=canvas.yview)
        container = tk.Frame(canvas)

        attendance_vars = {}
        for s in students:
            var = tk.StringVar(value="Present")
            attendance_vars[s['student_id']] = var
            f = tk.Frame(container, pady=5, relief="groove", borderwidth=1)
            f.pack(fill="x", padx=10, pady=2)
            tk.Label(f, text=f"{s['roll_no']} - {s['name']}", width=30, anchor="w").pack(side="left", padx=5)
            tk.OptionMenu(f, var, "Present", "Absent").pack(side="right", padx=5)

        canvas.create_window((0, 0), window=container, anchor="nw")
        canvas.configure(yscrollcommand=scroll_y.set)
        container.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.pack(side="left", fill="both", expand=True)
        scroll_y.pack(side="right", fill="y")

        def submit():
            att_date = date_entry.get()
            for sid, v in attendance_vars.items():
                mark_attendance(sid, selection["id"], v.get(), att_date)
            messagebox.showinfo("Success", "Attendance Saved.")
            win.destroy()

        tk.Button(win, text="Save Attendance", command=submit, bg=COLORS["success"], fg="white", pady=10).pack(fill="x")

    # ----------------------------
    # 3. FIXED: Marks with Limits (25/50)
    # ----------------------------
    def upload_marks_gui():
        selection = get_selected_course()
        if not selection: return
        
        students = get_course_students(selection["id"])
        win = Toplevel(root)
        win.title("Upload Marks")
        win.geometry("600x500")

        tk.Label(win, text="Mid Max: 25 | Final Max: 50", fg="red", font=FONTS["body"]).pack(pady=5)
        
        main_frame = tk.Frame(win)
        main_frame.pack(fill="both", expand=True)

        entries = {}
        for s in students:
            f = tk.Frame(main_frame, pady=5)
            f.pack(fill="x", padx=20)
            tk.Label(f, text=s['name'], width=20, anchor="w").pack(side="left")
            
            mid_e = tk.Entry(f, width=10)
            mid_e.pack(side="left", padx=10)
            mid_e.insert(0, "0")
            
            fin_e = tk.Entry(f, width=10)
            fin_e.pack(side="left", padx=10)
            fin_e.insert(0, "0")
            
            entries[s['student_id']] = (mid_e, fin_e)

        def submit():
            try:
                for sid, (m_e, f_e) in entries.items():
                    m_val = int(m_e.get())
                    f_val = int(f_e.get())
                    
                    # VALIDATION LOGIC
                    if m_val > 25 or f_val > 50:
                        messagebox.showerror("Limit Exceeded", f"Invalid marks for {sid}. Mid <= 25, Final <= 50.")
                        return
                    
                    upload_marks(sid, selection["id"], m_val, f_val)
                messagebox.showinfo("Success", "Marks Uploaded Successfully.")
                win.destroy()
            except ValueError:
                messagebox.showerror("Error", "Please enter valid numbers.")

        tk.Button(win, text="Submit Marks", command=submit, bg=COLORS["accent"], fg="white", pady=10).pack(fill="x")

    # ----------------------------
    # Dashboard Layout
    # ----------------------------
    sidebar = tk.Frame(root, bg=COLORS["sidebar"], width=250)
    sidebar.pack(side="left", fill="y")
    sidebar.pack_propagate(False)

    tk.Label(sidebar, text="TEACHER PANEL", font=FONTS["title"], bg=COLORS["sidebar"], fg="white").pack(pady=30)

    create_nav_btn(sidebar, "View Courses", view_courses_gui).pack(pady=5)
    create_nav_btn(sidebar, "Mark Attendance", mark_attendance_gui).pack(pady=5)
    create_nav_btn(sidebar, "Upload Marks", upload_marks_gui).pack(pady=5)
    
    create_nav_btn(sidebar, "Logout", root.destroy, COLORS["danger"]).pack(side="bottom", pady=30)

    content = tk.Frame(root, bg=COLORS["bg"])
    content.pack(side="right", fill="both", expand=True)
    tk.Label(content, text=f"Professor {user['name']}", font=("Segoe UI", 24, "bold"), bg=COLORS["bg"]).place(relx=0.5, rely=0.4, anchor="center")
    
    root.mainloop()