import tkinter as tk
from auth.login import login_user
from admin.admin_dashboard import admin_dashboard
from student.student_dashboard import student_dashboard
from teacher.teacher_dashboard import teacher_dashboard

# --- UI Configuration (Matching Dashboard) ---
COLORS = {
    "bg": "#f4f7f6",
    "card": "#ffffff",
    "primary": "#2c3e50",
    "accent": "#3498db",
    "text": "#333333",
    "error": "#e74c3c"
}

FONTS = {
    "title": ("Segoe UI", 16, "bold"),
    "label": ("Segoe UI", 10, "bold"),
    "entry": ("Segoe UI", 11),
    "button": ("Segoe UI", 10, "bold")
}

def login_screen(selected_role):
    root = tk.Tk()
    root.title(f"University Portal | {selected_role.capitalize()} Login")
    root.geometry("400x450")
    root.configure(bg=COLORS["bg"])

    # Center Container (Card)
    card = tk.Frame(root, bg=COLORS["card"], padx=30, pady=30, relief="solid", bd=0)
    # Using place to keep the login card perfectly centered
    card.place(relx=0.5, rely=0.5, anchor="center", width=320, height=380)

    # Title
    tk.Label(
        card, 
        text=f"{selected_role} LOGIN", 
        font=FONTS["title"], 
        bg=COLORS["card"], 
        fg=COLORS["primary"]
    ).pack(pady=(0, 20))

    # Input Fields
    field_text = "Roll Number" if selected_role == "STUDENT" else "Email Address"
    
    tk.Label(card, text=field_text, font=FONTS["label"], bg=COLORS["card"], fg=COLORS["text"]).pack(anchor="w")
    identifier_entry = tk.Entry(card, font=FONTS["entry"], relief="solid", bd=1)
    identifier_entry.pack(fill="x", pady=(5, 15), ipady=5)

    tk.Label(card, text="Password", font=FONTS["label"], bg=COLORS["card"], fg=COLORS["text"]).pack(anchor="w")
    password_entry = tk.Entry(card, font=FONTS["entry"], relief="solid", bd=1, show="●")
    password_entry.pack(fill="x", pady=(5, 5), ipady=5)

    # Error Message Area
    message = tk.Label(card, text="", font=("Segoe UI", 9), bg=COLORS["card"])
    message.pack(pady=5)

    def handle_login(event=None): # Added event=None for Enter key binding
        identifier = identifier_entry.get()
        password = password_entry.get()

        if not identifier or not password:
            message.config(text="Fields cannot be empty", fg=COLORS["error"])
            return

        user = login_user(identifier, password, selected_role)

        if user:
            root.destroy()
            if user["role"] == "ADMIN":
                admin_dashboard(user)
            elif user["role"] == "STUDENT":
                student_dashboard(user)
            elif user["role"] == "TEACHER":
                teacher_dashboard(user)
        else:
            message.config(text="Invalid credentials, try again", fg=COLORS["error"])

    # Styled Login Button
    btn = tk.Button(
        card, 
        text="SIGN IN", 
        command=handle_login,
        bg=COLORS["accent"], 
        fg="white", 
        font=FONTS["button"],
        relief="flat", 
        cursor="hand2",
        activebackground=COLORS["primary"],
        activeforeground="white"
    )
    btn.pack(fill="x", pady=20, ipady=8)

    # Bind the Enter key to the login function
    root.bind('<Return>', handle_login)

    # Hover effect for button
    btn.bind("<Enter>", lambda e: btn.config(bg=COLORS["primary"]))
    btn.bind("<Leave>", lambda e: btn.config(bg=COLORS["accent"]))

    root.mainloop()