import tkinter as tk
from tkinter import messagebox
import sqlite3
import hashlib
from faker import Faker
import requests
from twilio.rest import Client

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
# SEND SMS FUNCTION USING TWILIO
# ----------------------------
def send_sms(phone_number, message):
    try:
        # Twilio credentials (you need to sign up for Twilio and get these)
        account_sid = 'your_account_sid'
        auth_token = 'your_auth_token'
        client = Client(account_sid, auth_token)

        # Send SMS
        message = client.messages.create(
            body=message,
            from_='+1234567890',  # Your Twilio number
            to=phone_number
        )

        messagebox.showinfo("Success", "Message sent successfully!")
    except Exception as e:
        messagebox.showerror("Error", f"Failed to send SMS: {str(e)}")


# ----------------------------
# MAIN APP CLASS
# ----------------------------
class FakeDataApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Fake Data Generator App")
        self.root.geometry("400x600")
        self.root.configure(bg="#3A4A6C")

        self.create_login_screen()

    # ------------------------
    # LOGIN SCREEN
    # ------------------------
    def create_login_screen(self):
        self.clear_screen()

        tk.Label(self.root, text="Login", font=("Arial", 20, "bold"), bg="#3A4A6C", fg="white").pack(pady=20)

        tk.Label(self.root, text="Username", bg="#3A4A6C", fg="white", font=("Arial", 12)).pack()
        self.username_entry = tk.Entry(self.root, font=("Arial", 12), bd=2, relief="solid")
        self.username_entry.pack(pady=10, ipady=5, ipadx=10)

        tk.Label(self.root, text="Password", bg="#3A4A6C", fg="white", font=("Arial", 12)).pack()
        self.password_entry = tk.Entry(self.root, show="*", font=("Arial", 12), bd=2, relief="solid")
        self.password_entry.pack(pady=10, ipady=5, ipadx=10)

        tk.Button(self.root, text="Login", command=self.login, font=("Arial", 12, "bold"), bg="#4CAF50", fg="white",
                  relief="solid", width=20).pack(pady=15)
        tk.Button(self.root, text="Register", command=self.register, font=("Arial", 12, "bold"), bg="#FF9800",
                  fg="white", relief="solid", width=20).pack()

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

        tk.Label(self.root, text="Fake Data Generator", font=("Arial", 16, "bold"), bg="#3A4A6C", fg="white").pack(
            pady=20)

        self.output_box = tk.Text(self.root, height=10, width=40, font=("Arial", 12), bd=2, relief="solid")
        self.output_box.pack(pady=10)

        tk.Button(self.root, text="Generate Fake Person", command=self.generate_fake_person, font=("Arial", 12, "bold"),
                  bg="#4CAF50", fg="white", relief="solid", width=20).pack(pady=5)
        tk.Button(self.root, text="Generate Fake Company", command=self.generate_fake_company,
                  font=("Arial", 12, "bold"), bg="#FF9800", fg="white", relief="solid", width=20).pack(pady=5)

        # URL Shortening Section
        self.url_label = tk.Label(self.root, text="Enter URL to shorten:", bg="#3A4A6C", fg="white", font=("Arial", 12))
        self.url_label.pack(pady=5)

        self.url_entry = tk.Entry(self.root, font=("Arial", 12), bd=2, relief="solid")
        self.url_entry.pack(pady=10, ipady=5, ipadx=10)

        self.short_url_button = tk.Button(self.root, text="Shorten URL", command=self.short_url,
                                          font=("Arial", 12, "bold"), bg="#FF9800", fg="white", relief="solid",
                                          width=20)
        self.short_url_button.pack(pady=5)

        # SMS Section
        self.sms_label = tk.Label(self.root, text="Enter Phone Number:", bg="#3A4A6C", fg="white", font=("Arial", 12))
        self.sms_label.pack(pady=5)

        self.phone_entry = tk.Entry(self.root, font=("Arial", 12), bd=2, relief="solid")
        self.phone_entry.pack(pady=10, ipady=5, ipadx=10)

        self.sms_button = tk.Button(self.root, text="Send SMS", command=self.send_sms_gui, font=("Arial", 12, "bold"),
                                    bg="#4CAF50", fg="white", relief="solid", width=20)
        self.sms_button.pack(pady=5)

        # Logout Button (moved below Send SMS)
        tk.Button(self.root, text="Logout", command=self.create_login_screen, font=("Arial", 12, "bold"), bg="#F44336",
                  fg="white", relief="solid", width=20).pack(pady=20)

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
    # SEND SMS FUNCTION
    # ------------------------
    def send_sms_gui(self):
        phone_number = self.phone_entry.get()
        message = "This is a test SMS message from the Fake Data Generator app."
        send_sms(phone_number, message)

    # ------------------------
    # HELPER: CLEAR SCREEN
    # ------------------------
    def clear_screen(self):
        for widget in self.root.winfo_children():
            widget.destroy()


# ----------------------------
# RUN THE APP
# ----------------------------
root = tk.Tk()
app = FakeDataApp(root)
root.mainloop()
