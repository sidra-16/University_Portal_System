import tkinter as tk
from tkinter import messagebox, ttk
from student.student_services import (
    get_registered_courses,
    get_attendance,
    get_marks,
    get_student_profile,
    update_student_profile,
    change_student_password,
    get_student_notifications  # NEW: Import the MongoDB service
)

# --- Theme Configuration ---
COLORS = {
    "bg": "#f4f7f6",
    "sidebar": "#2c3e50",
    "accent": "#3498db",
    "text_dark": "#2c3e50",
    "text_light": "#ffffff",
    "success": "#27ae60",
    "danger": "#e74c3c",
    "white": "#ffffff",
    "notify_bg": "#ecf0f1"
}

FONTS = {
    "title": ("Segoe UI", 16, "bold"),
    "header": ("Segoe UI", 12, "bold"),
    "body": ("Segoe UI", 10),
    "button": ("Segoe UI", 10, "bold"),
    "small": ("Segoe UI", 8, "italic")
}

def student_dashboard(user):
    root = tk.Tk()
    root.title(f"Student Portal | {user['name']}")
    root.geometry("1000x600") # Slightly wider to accommodate content
    root.configure(bg=COLORS["bg"])

    # ----------------------------
    # UI Helper Functions
    # ----------------------------
    def create_nav_btn(parent, text, command, color=COLORS["accent"]):
        btn = tk.Button(
            parent, text=text, command=command,
            bg=color, fg=COLORS["text_light"], font=FONTS["button"],
            activebackground=COLORS["sidebar"], activeforeground="white",
            relief="flat", width=22, pady=10, cursor="hand2"
        )
        btn.bind("<Enter>", lambda e: btn.config(bg="#1a252f"))
        btn.bind("<Leave>", lambda e: btn.config(bg=color))
        return btn

    def create_table_window(title, columns):
        win = tk.Toplevel(root)
        win.title(title)
        win.geometry("700x400")
        win.configure(bg=COLORS["bg"])
        
        tk.Label(win, text=title, font=FONTS["title"], bg=COLORS["bg"], fg=COLORS["text_dark"]).pack(pady=15)
        
        tree_frame = tk.Frame(win)
        tree_frame.pack(padx=20, pady=10, fill="both", expand=True)

        tree = ttk.Treeview(tree_frame, columns=columns, show="headings")
        style = ttk.Style()
        style.configure("Treeview.Heading", font=FONTS["header"])
        style.configure("Treeview", font=FONTS["body"], rowheight=25)

        for col in columns:
            tree.heading(col, text=col.title())
            tree.column(col, anchor="center", width=100)

        sb = ttk.Scrollbar(tree_frame, orient="vertical", command=tree.yview)
        tree.configure(yscroll=sb.set)
        
        tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        return win, tree

    # ----------------------------
    # Action Functions
    # ----------------------------

    # NEW: MongoDB Notification Viewer
    def view_notifications():
        notes = get_student_notifications(user["user_id"])
        win = tk.Toplevel(root)
        win.title("My Notifications")
        win.geometry("500x500")
        win.configure(bg=COLORS["bg"])

        tk.Label(win, text="Notifications (from MongoDB)", font=FONTS["title"], bg=COLORS["bg"], fg=COLORS["accent"]).pack(pady=15)

        if not notes:
            tk.Label(win, text="No new notifications found.", font=FONTS["body"], bg=COLORS["bg"]).pack(pady=50)
            return

        # Container for notifications
        container = tk.Frame(win, bg=COLORS["bg"])
        container.pack(fill="both", expand=True, padx=20)

        canvas = tk.Canvas(container, bg=COLORS["bg"], highlightthickness=0)
        scrollbar = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=COLORS["bg"])

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        for n in notes:
            card = tk.Frame(scrollable_frame, bg=COLORS["white"], padx=15, pady=10, highlightbackground="#ddd", highlightthickness=1)
            card.pack(fill="x", pady=5)
            
            # Format date from MongoDB datetime object
            date_text = n['created_at'].strftime("%Y-%m-%d %H:%M")
            
            tk.Label(card, text=date_text, font=FONTS["small"], bg=COLORS["white"], fg="grey").pack(anchor="w")
            tk.Label(card, text=n['message'], font=FONTS["body"], bg=COLORS["white"], fg=COLORS["text_dark"], wraplength=400, justify="left").pack(anchor="w", pady=(5,0))

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def view_courses():
        courses = get_registered_courses(user["user_id"])
        if not courses:
            messagebox.showinfo("Courses", "No courses registered.")
            return
        
        cols = ("code", "name", "credits", "dept")
        win, tree = create_table_window("My Registered Courses", cols)
        for c in courses:
            tree.insert("", tk.END, values=(c['course_code'], c['course_name'], c['credit_hours'], c['department']))

    def view_attendance():
        records = get_attendance(user["user_id"])
        if not records:
            messagebox.showinfo("Attendance", "No attendance records found.")
            return
        
        cols = ("course", "date", "status")
        win, tree = create_table_window("Attendance Records", cols)
        for r in records:
            tree.insert("", tk.END, values=(r['course_code'], r['attendance_date'], r['status']))

    def view_marks():
        marks = get_marks(user["user_id"])
        if not marks:
            messagebox.showinfo("Marks", "No marks available yet.")
            return
        
        cols = ("course", "mid", "final", "total")
        win, tree = create_table_window("Academic Marks", cols)
        for m in marks:
            tree.insert("", tk.END, values=(m['course_code'], m['mid_marks'], m['final_marks'], m['total_marks']))

    def edit_profile():
        profile = get_student_profile(user["user_id"])
        win = tk.Toplevel(root)
        win.title("Update Profile")
        win.geometry("400x450")
        win.configure(bg=COLORS["bg"], padx=30, pady=20)

        tk.Label(win, text="Edit Profile", font=FONTS["title"], bg=COLORS["bg"]).pack(pady=10)
        
        fields = ["Name", "Email", "Phone", "Address"]
        entries = {}
        for f in fields:
            tk.Label(win, text=f, font=FONTS["body"], bg=COLORS["bg"]).pack(anchor="w")
            e = tk.Entry(win, font=FONTS["body"], relief="solid", bd=1)
            e.pack(fill="x", pady=(0, 10), ipady=3)
            e.insert(0, profile[f.lower()])
            entries[f] = e

        def submit():
            success, msg = update_student_profile(
                user["user_id"], entries["Name"].get(), entries["Email"].get(), 
                entries["Phone"].get(), entries["Address"].get()
            )
            if success:
                messagebox.showinfo("Success", msg)
                win.destroy()
            else:
                messagebox.showerror("Error", msg)

        tk.Button(win, text="Save Changes", command=submit, bg=COLORS["success"], 
                  fg="white", font=FONTS["button"], relief="flat", pady=8).pack(fill="x", pady=20)

    def change_password_gui():
        win = tk.Toplevel(root)
        win.title("Security")
        win.geometry("350x350")
        win.configure(bg=COLORS["bg"], padx=30, pady=20)

        tk.Label(win, text="Change Password", font=FONTS["title"], bg=COLORS["bg"]).pack(pady=10)
        
        tk.Label(win, text="Old Password", bg=COLORS["bg"]).pack(anchor="w")
        old_e = tk.Entry(win, show="●", relief="solid")
        old_e.pack(fill="x", pady=5)

        tk.Label(win, text="New Password", bg=COLORS["bg"]).pack(anchor="w")
        new_e = tk.Entry(win, show="●", relief="solid")
        new_e.pack(fill="x", pady=5)

        tk.Label(win, text="Confirm New Password", bg=COLORS["bg"]).pack(anchor="w")
        conf_e = tk.Entry(win, show="●", relief="solid")
        conf_e.pack(fill="x", pady=5)

        def submit():
            if new_e.get() != conf_e.get():
                messagebox.showerror("Error", "Passwords do not match!")
                return
            success, msg = change_student_password(user["user_id"], old_e.get(), new_e.get())
            if success:
                messagebox.showinfo("Success", msg)
                win.destroy()
            else:
                messagebox.showerror("Error", msg)

        tk.Button(win, text="Update Password", command=submit, bg=COLORS["sidebar"], 
                  fg="white", font=FONTS["button"], relief="flat", pady=8).pack(fill="x", pady=20)

    # ----------------------------
    # Main Layout
    # ----------------------------
    # Sidebar
    sidebar = tk.Frame(root, bg=COLORS["sidebar"], width=250)
    sidebar.pack(side="left", fill="y")
    sidebar.pack_propagate(False)

    tk.Label(sidebar, text="STUDENT PORTAL", font=FONTS["title"], bg=COLORS["sidebar"], fg="white").pack(pady=30)

    create_nav_btn(sidebar, "Registered Courses", view_courses).pack(pady=5)
    create_nav_btn(sidebar, "Attendance Records", view_attendance).pack(pady=5)
    create_nav_btn(sidebar, "Academic Marks", view_marks).pack(pady=5)
    
    # NEW: Notification Button
    create_nav_btn(sidebar, "Notifications", view_notifications, color="#f39c12").pack(pady=5)
    
    tk.Frame(sidebar, height=1, bg="#555").pack(fill="x", padx=20, pady=20)
    
    create_nav_btn(sidebar, "Profile Settings", edit_profile).pack(pady=5)
    create_nav_btn(sidebar, "Change Password", change_password_gui).pack(pady=5)
    create_nav_btn(sidebar, "Logout", root.destroy, COLORS["danger"]).pack(side="bottom", pady=30)

    # Content Area
    content = tk.Frame(root, bg=COLORS["bg"])
    content.pack(side="right", fill="both", expand=True)

    tk.Label(
        content, text=f"Welcome, {user['name']}", font=("Segoe UI", 22, "bold"),
        bg=COLORS["bg"], fg=COLORS["text_dark"]
    ).place(relx=0.5, rely=0.4, anchor="center")

    tk.Label(
        content, text="View your academic progress and manage your account settings.",
        font=FONTS["body"], bg=COLORS["bg"], fg="grey"
    ).place(relx=0.5, rely=0.5, anchor="center")

    root.mainloop()