import tkinter as tk
from tkinter import messagebox, font
import tkinter.ttk as ttk
from tkinter.scrolledtext import ScrolledText
import sqlite3
import hashlib
from faker import Faker
import requests

# Initialize Faker for generating fake data
fake = Faker()

# ----------------------------
# DATABASE SETUP
# ----------------------------
conn = sqlite3.connect("users.db")
cursor = conn.cursor()

# Create a users table if it doesn't exist
cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    username TEXT PRIMARY KEY,
    password TEXT
)
""")
conn.commit()


# ----------------------------
# HELPER FUNCTIONS
# ----------------------------

# Hash passwords for security
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


# ----------------------------
# URL SHORTENING FUNCTION
# ----------------------------
def shorten_url(url):
    try:
        # Use TinyURL to shorten the URL
        response = requests.get(f"http://tinyurl.com/api-create.php?url={url}")
        shortened_url = response.text
        return shortened_url
    except Exception as e:
        messagebox.showerror("Error", f"Failed to shorten URL: {str(e)}")
        return None


# ----------------------------
# SIMULATED LOCAL "SMS" NOTIFICATION
# ----------------------------
def simulate_sms(phone_number, message):
    """Simulate sending an SMS locally.

    This does NOT contact any external service. It just shows
    a popup so you can test the workflow without real SMS/email.
    """
    if not phone_number:
        messagebox.showwarning("Error", "Please enter a phone number.")
        return

    preview = f"To: {phone_number}\n\nMessage:\n{message}"
    messagebox.showinfo("Simulated SMS", preview)

# ----------------------------
# MAIN APP CLASS
# ----------------------------
class FakeDataApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Fake Data Generator App")
        # make window a sensible default size and allow resizing
        self.root.geometry("520x640")
        self.root.minsize(480, 560)

        # Themed widgets and fonts
        self.style = ttk.Style(self.root)
        try:
            # prefer a modern theme on Windows/Linux if available
            self.style.theme_use('clam')
        except Exception:
            pass

        self.base_font = font.nametofont("TkDefaultFont")
        self.base_font.configure(size=10)
        self.header_font = (self.base_font.actual('family'), 16, 'bold')
        self.title_fg = '#FFFFFF'

        # Main container frame
        self.container = ttk.Frame(self.root, padding=(16, 12, 16, 12))
        self.container.pack(fill=tk.BOTH, expand=True)

        self.create_login_screen()

    # ------------------------
    # LOGIN SCREEN
    # ------------------------
    def create_login_screen(self):
        self.clear_screen()

        # Card frame for login
        card = ttk.Frame(self.container, padding=20, style='Card.TFrame')
        card.place(relx=0.5, rely=0.18, anchor='n', relwidth=0.9)

        header = ttk.Label(card, text='Welcome', font=self.header_font)
        header.pack(pady=(0, 12))

        # Username
        user_label = ttk.Label(card, text='Username:')
        user_label.pack(anchor='w')
        self.username_entry = ttk.Entry(card)
        self.username_entry.pack(fill='x', pady=6)

        # Password
        pass_label = ttk.Label(card, text='Password:')
        pass_label.pack(anchor='w')
        self.password_entry = ttk.Entry(card, show='*')
        self.password_entry.pack(fill='x', pady=6)

        # Buttons
        btn_frame = ttk.Frame(card)
        btn_frame.pack(pady=(12, 0), fill='x')

        login_btn = ttk.Button(btn_frame, text='Login', command=self.login, style='Primary.TButton')
        login_btn.pack(side='left', expand=True, fill='x', padx=(0, 6))

        register_btn = ttk.Button(btn_frame, text='Register', command=self.register)
        register_btn.pack(side='left', expand=True, fill='x', padx=(6, 0))

    # ------------------------
    # REGISTER FUNCTION
    # ------------------------
    def register(self):
        username = self.username_entry.get()
        password = self.password_entry.get()

        if not username or not password:
            messagebox.showwarning("Error", "Please fill in all fields.")
            return

        hashed = hash_password(password)

        try:
            cursor.execute("INSERT INTO users VALUES (?, ?)", (username, hashed))
            conn.commit()
            messagebox.showinfo("Success", "Registration successful! You can now log in.")
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "Username already exists!")

    # ------------------------
    # LOGIN FUNCTION
    # ------------------------
    def login(self):
        username = self.username_entry.get()
        password = self.password_entry.get()
        hashed = hash_password(password)

        cursor.execute("SELECT * FROM users WHERE username = ? AND password = ?", (username, hashed))
        user = cursor.fetchone()

        if user:
            messagebox.showinfo("Login", "Login successful!")
            self.create_generator_screen()
        else:
            messagebox.showerror("Error", "Invalid username or password!")

    # ------------------------
    # FAKE DATA GENERATOR SCREEN
    # ------------------------
    def create_generator_screen(self):
        self.clear_screen()

        # Top title
        title = ttk.Label(self.container, text='Fake Data Generator', font=self.header_font)
        title.pack(pady=(6, 12))

        # Main content area: controls (left) + output (right)
        content = ttk.Frame(self.container)
        content.pack(fill='both', expand=True)

        controls = ttk.Frame(content)
        controls.pack(side='left', fill='y', padx=(0, 12), pady=6)

        # Output box (scrollable)
        self.output_box = ScrolledText(content, width=40, height=18, wrap='word')
        self.output_box.pack(side='right', fill='both', expand=True)

        # Generate buttons
        gen_frame = ttk.LabelFrame(controls, text='Generate')
        gen_frame.pack(fill='x', pady=6)

        gen_person = ttk.Button(gen_frame, text='Fake Person', command=self.generate_fake_person, style='Primary.TButton')
        gen_person.pack(fill='x', pady=6)

        gen_company = ttk.Button(gen_frame, text='Fake Company', command=self.generate_fake_company)
        gen_company.pack(fill='x', pady=6)

        # URL Shortening
        url_frame = ttk.LabelFrame(controls, text='URL Shortener')
        url_frame.pack(fill='x', pady=6)

        self.url_entry = ttk.Entry(url_frame)
        self.url_entry.pack(fill='x', pady=6)

        self.short_url_button = ttk.Button(url_frame, text='Shorten URL', command=self.short_url)
        self.short_url_button.pack(fill='x', pady=6)

        # Simulated SMS section (local only)
        sms_frame = ttk.LabelFrame(controls, text='SMS (Simulated)')
        sms_frame.pack(fill='x', pady=6)

        self.phone_entry = ttk.Entry(sms_frame)
        self.phone_entry.pack(fill='x', pady=6)

        self.sms_button = ttk.Button(sms_frame, text='Send SMS', command=self.send_sms_gui)
        self.sms_button.pack(fill='x', pady=6)

        # Logout
        logout = ttk.Button(controls, text='Logout', command=self.create_login_screen)
        logout.pack(side='bottom', fill='x', pady=(12, 0))

        # Apply some style customizations for a cleaner look
        try:
            self.style.configure('Card.TFrame', background='#F7F9FC')
            self.style.configure('Primary.TButton', foreground='#FFFFFF', background='#4CAF50')
        except Exception:
            pass

    # ------------------------
    # GENERATE FAKE DATA
    # ------------------------
    def generate_fake_person(self):
        fake_person = f"Name: {fake.name()}\nEmail: {fake.email()}\nPhone: {fake.phone_number()}\nAddress: {fake.address()}\n"
        self.output_box.delete(1.0, tk.END)
        self.output_box.insert(tk.END, fake_person)

    def generate_fake_company(self):
        fake_company = f"Company: {fake.company()}\nJob: {fake.job()}\nCatchphrase: {fake.catch_phrase()}\n"
        self.output_box.delete(1.0, tk.END)
        self.output_box.insert(tk.END, fake_company)

    # ------------------------
    # SHORTEN URL FUNCTION
    # ------------------------
    def short_url(self):
        url = self.url_entry.get()
        shortened = shorten_url(url)
        if shortened:
            # Show in messagebox
            messagebox.showinfo("Shortened URL", f"Shortened URL: {shortened}")

            # Also show the shortened URL in the output box
            self.output_box.delete(1.0, tk.END)  # Clear previous content
            self.output_box.insert(tk.END, f"Shortened URL: {shortened}\n")

    # ------------------------
    # SEND SIMULATED SMS
    # ------------------------
    def send_sms_gui(self):
        phone_number = self.phone_entry.get()
        message = "This is a test SMS message from the Fake Data Generator app."
        simulate_sms(phone_number, message)

    # ------------------------
    # HELPER: CLEAR SCREEN
    # ------------------------
    def clear_screen(self):
        for widget in self.container.winfo_children():
            widget.destroy()


# ----------------------------
# RUN THE APP
# ----------------------------
if __name__ == '__main__':
    root = tk.Tk()
    app = FakeDataApp(root)
    root.mainloop()
