import tkinter as tk
from gui.login_gui import login_screen

# --- Style Configuration ---
COLORS = {
    "bg": "#f4f7f6",        # Light grey background
    "header": "#2c3e50",    # Dark navy blue
    "white": "#ffffff",
    "text": "#333333",
    "admin": "#e74c3c",     # Red
    "teacher": "#27ae60",   # Green
    "student": "#3498db"    # Blue
}

FONTS = {
    "title": ("Segoe UI", 20, "bold"),
    "subtitle": ("Segoe UI", 10),
    "card": ("Segoe UI", 12, "bold"),
    "btn": ("Segoe UI", 10, "bold")
}

def role_selection():
    root = tk.Tk()
    root.title("University Portal | Welcome")
    root.geometry("850x500")
    root.configure(bg=COLORS["bg"])

    # --- Top Banner ---
    header = tk.Frame(root, bg=COLORS["header"], height=150)
    header.pack(fill="x", side="top")
    header.pack_propagate(False)

    tk.Label(
        header, text="UNIVERSITY PORTAL", 
        font=FONTS["title"], fg="white", bg=COLORS["header"]
    ).pack(pady=(40, 5))
    
    tk.Label(
        header, text="Please select your access level to continue", 
        font=FONTS["subtitle"], fg="#bdc3c7", bg=COLORS["header"]
    ).pack()

    # --- Main Container for Cards ---
    container = tk.Frame(root, bg=COLORS["bg"])
    container.pack(expand=True)

    def select_role(role):
        root.destroy()
        login_screen(role)

    def create_card(role_name, color, icon):
        # Card Frame
        card = tk.Frame(container, bg=COLORS["white"], padx=25, pady=25, relief="flat")
        card.pack(side="left", padx=15)

        # Icon Label (Using Emojis for simplicity, works on all systems)
        tk.Label(card, text=icon, font=("Arial", 45), bg=COLORS["white"], fg=color).pack(pady=10)
        
        # Role Label
        tk.Label(card, text=role_name, font=FONTS["card"], bg=COLORS["white"], fg=COLORS["text"]).pack()

        # Action Button
        btn = tk.Button(
            card, 
            text=f"Login as {role_name.capitalize()}", 
            command=lambda: select_role(role_name),
            bg=color, 
            fg="white", 
            font=FONTS["btn"],
            relief="flat", 
            width=18,
            cursor="hand2",
            pady=8
        )
        btn.pack(pady=20)

        # Hover Effects
        def on_enter(e): btn.config(bg=COLORS["header"])
        def on_leave(e): btn.config(bg=color)
        btn.bind("<Enter>", on_enter)
        btn.bind("<Leave>", on_leave)

    # Create the Cards
    create_card("ADMIN", COLORS["admin"], "🛠")
    create_card("TEACHER", COLORS["teacher"], "👨‍🏫")
    create_card("STUDENT", COLORS["student"], "🎓")

    # --- Footer ---
    tk.Label(
        root, text="Unauthorized access is strictly prohibited", 
        font=("Segoe UI", 8), fg="grey", bg=COLORS["bg"]
    ).pack(side="bottom", pady=20)

    root.mainloop()