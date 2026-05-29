import tkinter as tk
from tkinter import messagebox, ttk, simpledialog
from admin.admin_services import (
    add_student, add_teacher, add_course, assign_teacher,
    enroll_student,  # Added this import
    view_students, view_teachers, view_courses
)

# --- UI Configuration ---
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

def admin_dashboard(user):
    root = tk.Tk()
    root.title("University Management Portal | Admin")
    root.geometry("1000x700") # Increased size to fit new buttons
    root.configure(bg=COLORS["bg"])

    # ----------------------------
    # Helper Functions
    # ----------------------------
    def create_styled_button(parent, text, command, color=COLORS["accent"]):
        btn = tk.Button(
            parent, text=text, command=command,
            bg=color, fg=COLORS["text_light"], font=FONTS["button"],
            activebackground=COLORS["sidebar"], activeforeground="white",
            relief="flat", width=22, pady=8, cursor="hand2"
        )
        btn.bind("<Enter>", lambda e: btn.config(bg="#1a252f"))
        btn.bind("<Leave>", lambda e: btn.config(bg=color))
        return btn

    def setup_form_window(title, size, labels):
        win = tk.Toplevel(root)
        win.title(title)
        win.geometry(size)
        win.configure(bg=COLORS["bg"], padx=20, pady=20)
        win.grab_set() # Focus on this window
        
        tk.Label(win, text=title, font=FONTS["title"], bg=COLORS["bg"], fg=COLORS["text_dark"]).pack(pady=(0, 20))
        
        form_frame = tk.Frame(win, bg=COLORS["bg"])
        form_frame.pack(fill="both", expand=True)
        
        entries = {}
        for i, lbl in enumerate(labels):
            row, col = divmod(i, 2)
            tk.Label(form_frame, text=lbl, font=FONTS["body"], bg=COLORS["bg"]).grid(row=row*2, column=col, sticky="w", padx=10)
            entry = tk.Entry(form_frame, font=FONTS["body"], relief="solid", bd=1)
            entry.grid(row=row*2+1, column=col, sticky="ew", padx=10, pady=(0, 10))
            entries[lbl] = entry
            form_frame.grid_columnconfigure(col, weight=1)
            
        return win, entries

    # ----------------------------
    # GUI Action Functions
    # ----------------------------
    def add_student_gui():
        labels = ["Name", "Email", "Password", "Roll No", "Department", "Semester", "Phone", "Address"]
        win, entries = setup_form_window("Register New Student", "550x450", labels)
        def submit():
            data = [entries[lbl].get() for lbl in labels]
            if any(not d for d in data):
                messagebox.showwarning("Input Error", "All fields are required.")
                return
            success, msg = add_student(*data)
            if success: messagebox.showinfo("Success", msg); win.destroy()
            else: messagebox.showerror("Error", msg)
        create_styled_button(win, "Confirm Registration", submit, COLORS["success"]).pack(pady=10)

    def add_teacher_gui():
        labels = ["Name", "Email", "Password", "Department", "Designation", "Phone"]
        win, entries = setup_form_window("Register New Teacher", "550x380", labels)
        def submit():
            data = [entries[lbl].get() for lbl in labels]
            success, msg = add_teacher(*data)
            if success: messagebox.showinfo("Success", msg); win.destroy()
            else: messagebox.showerror("Error", msg)
        create_styled_button(win, "Confirm Registration", submit, COLORS["success"]).pack(pady=10)

    def add_course_gui():
        labels = ["Course Code", "Course Name", "Credit Hours", "Department"]
        win, entries = setup_form_window("Create New Course", "500x300", labels)
        def submit():
            data = [entries[lbl].get() for lbl in labels]
            success, msg = add_course(*data)
            if success: messagebox.showinfo("Success", msg); win.destroy()
            else: messagebox.showerror("Error", msg)
        create_styled_button(win, "Create Course", submit, COLORS["success"]).pack(pady=10)

    # NEW: Linking Functions
    def enroll_student_gui():
        s_id = simpledialog.askinteger("Enrollment", "Enter Student User ID:", parent=root)
        if s_id is None: return
        c_id = simpledialog.askinteger("Enrollment", "Enter Course ID:", parent=root)
        if c_id is None: return
        
        success, msg = enroll_student(s_id, c_id)
        if success: messagebox.showinfo("Success", msg)
        else: messagebox.showerror("Error", msg)

    def assign_teacher_gui():
        t_id = simpledialog.askinteger("Assignment", "Enter Teacher User ID:", parent=root)
        if t_id is None: return
        c_id = simpledialog.askinteger("Assignment", "Enter Course ID:", parent=root)
        if c_id is None: return
        
        success, msg = assign_teacher(c_id, t_id)
        if success: messagebox.showinfo("Success", msg)
        else: messagebox.showerror("Error", msg)

    def view_table(data_func, title):
        data = data_func()
        if not data:
            messagebox.showinfo(title, f"No {title} records found.")
            return
        win = tk.Toplevel(root)
        win.title(f"Viewing: {title}")
        win.geometry("900x500")
        cols = list(data[0].keys())
        tree = ttk.Treeview(win, columns=cols, show="headings")
        for col in cols:
            tree.heading(col, text=col.replace("_", " ").title())
            tree.column(col, anchor="center", width=100)
        for row in data:
            tree.insert("", tk.END, values=list(row.values()))
        tree.pack(fill="both", expand=True)

    # ----------------------------
    # Main Layout
    # ----------------------------
    sidebar = tk.Frame(root, bg=COLORS["sidebar"], width=260)
    sidebar.pack(side="left", fill="y")
    sidebar.pack_propagate(False)

    tk.Label(sidebar, text="ADMIN PANEL", font=FONTS["title"], bg=COLORS["sidebar"], fg="white").pack(pady=20)
    
    # Registration Section
    tk.Label(sidebar, text="REGISTRATION", font=FONTS["body"], bg=COLORS["sidebar"], fg="#bdc3c7").pack(anchor="w", padx=20)
    create_styled_button(sidebar, "Add Student", add_student_gui).pack(pady=5)
    create_styled_button(sidebar, "Add Teacher", add_teacher_gui).pack(pady=5)
    create_styled_button(sidebar, "Add Course", add_course_gui).pack(pady=5)
    
    # Linking Section (NEW)
    tk.Label(sidebar, text="COURSE MGMT", font=FONTS["body"], bg=COLORS["sidebar"], fg="#bdc3c7").pack(anchor="w", padx=20, pady=(15, 0))
    create_styled_button(sidebar, "Enroll Student", enroll_student_gui).pack(pady=5)
    create_styled_button(sidebar, "Assign Teacher", assign_teacher_gui).pack(pady=5)
    
    # View Section
    tk.Label(sidebar, text="RECORDS", font=FONTS["body"], bg=COLORS["sidebar"], fg="#bdc3c7").pack(anchor="w", padx=20, pady=(15, 0))
    create_styled_button(sidebar, "View Students", lambda: view_table(view_students, "Students")).pack(pady=5)
    create_styled_button(sidebar, "View Teachers", lambda: view_table(view_teachers, "Teachers")).pack(pady=5)
    create_styled_button(sidebar, "View Courses", lambda: view_table(view_courses, "Courses")).pack(pady=5)

    create_styled_button(sidebar, "Logout", root.destroy, COLORS["danger"]).pack(side="bottom", pady=20)

    # Main Content Area
    content = tk.Frame(root, bg=COLORS["bg"])
    content.pack(side="right", fill="both", expand=True)

    tk.Label(content, text=f"Welcome back,\n{user['name']}", font=("Segoe UI", 24, "bold"), 
             bg=COLORS["bg"], fg=COLORS["text_dark"]).place(relx=0.5, rely=0.4, anchor="center")
    
    root.mainloop()