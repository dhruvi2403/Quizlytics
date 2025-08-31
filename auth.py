import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import datetime
import os
import re
import hashlib
from dashboard import QuizlyticsDashboard

class QuizlyticsAuth:
    def __init__(self, root):
        self.root = root
        self.root.title("Quizlytics - Login")
        self.root.geometry("800x500")
        self.root.minsize(800, 500)
        
        self.colors = {
            "primary": "#4a6cd4",      # Blue
            "secondary": "#f9a826",    # Orange/Yellow
            "accent1": "#ff5e7d",      # Pink
            "accent2": "#4cd97b",      # Green
            "accent3": "#9c6ade",      # Purple
            "light": "#f5f7fa",        # Light gray/white
            "dark": "#2d3748",         # Dark gray
        }
        
        # Initialize database
        self.init_database()
        
        self.create_login_interface()
        
    def init_database(self):
        if not os.path.exists('data'):
            os.makedirs('data')
        
        conn = sqlite3.connect('data/quizlytics.db')
        cursor = conn.cursor()
        
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            signup_date TEXT NOT NULL
        )
        ''')
        
        cursor.execute('''
                CREATE TABLE IF NOT EXISTS quiz_results (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    subject TEXT,
                    difficulty TEXT,
                    correct_answers INTEGER,
                    total_questions INTEGER,
                    time_taken INTEGER,
                    date_taken TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
        #  questions 
        conn_questions = sqlite3.connect('data/quizlytics.db')  
        cursor_questions = conn_questions.cursor()
        
        cursor_questions.execute('''
        CREATE TABLE IF NOT EXISTS questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject TEXT NOT NULL,
            difficulty TEXT NOT NULL,
            question TEXT NOT NULL,
            option_a TEXT NOT NULL,
            option_b TEXT NOT NULL,
            option_c TEXT NOT NULL,
            option_d TEXT NOT NULL,
            correct_answer TEXT NOT NULL
        )
        ''')
        
        cursor_questions.execute("SELECT COUNT(*) FROM questions")
        count = cursor_questions.fetchone()[0]
        
        if count == 0:
            sample_questions = [
                # Mathematics - Easy
                ('Mathematics', 'Easy', 'What is 2 + 2?', '3', '4', '5', '6', '4'),
                ('Mathematics', 'Easy', 'What is 5 x 5?', '20', '25', '30', '35', '25'),
                ('Mathematics', 'Easy', 'What is 10 ÷ 2?', '5', '6', '4', '3', '5'),
                
                # Mathematics - Medium
                ('Mathematics', 'Medium', 'Solve: 3x + 5 = 14', 'x = 3', 'x = 4', 'x = 5', 'x = 2', 'x = 3'),
                ('Mathematics', 'Medium', 'What is the square root of 64?', '6', '7', '8', '9', '8'),
                ('Mathematics', 'Medium', 'What is 15% of 200?', '20', '30', '25', '35', '30'),
                
                # Mathematics - Hard
                ('Mathematics', 'Hard', 'Solve: 2x² - 5x + 3 = 0', 'x = 1, x = 1.5', 'x = 2, x = 0.5', 'x = 1, x = 3', 'x = 0.5, x = 3', 'x = 1, x = 1.5'),
                ('Mathematics', 'Hard', 'What is the derivative of f(x) = x³?', 'f\'(x) = x²', 'f\'(x) = 3x²', 'f\'(x) = 3x', 'f\'(x) = 6x', 'f\'(x) = 3x²'),
                
                # Science - Easy
                ('Science', 'Easy', 'What is the chemical symbol for water?', 'H2O', 'CO2', 'O2', 'N2', 'H2O'),
                ('Science', 'Easy', 'Which planet is closest to the Sun?', 'Venus', 'Earth', 'Mars', 'Mercury', 'Mercury'),
                ('Science', 'Easy', 'What is the process by which plants make their own food?', 'Respiration', 'Photosynthesis', 'Decomposition', 'Fermentation', 'Photosynthesis'),
                
                # Science - Medium
                ('Science', 'Medium', 'What is the powerhouse of the cell?', 'Nucleus', 'Mitochondria', 'Ribosome', 'Golgi apparatus', 'Mitochondria'),
                ('Science', 'Medium', 'What is the speed of light?', '300,000 km/s', '150,000 km/s', '200,000 km/s', '250,000 km/s', '300,000 km/s'),
                ('Science', 'Medium', 'What is the scientific term for the "building blocks of life"?', 'Cells', 'Molecules', 'Tissues', 'Organisms', 'Cells'),

                #Science - Hard
                ('Science', 'Hard', 'What is the term for the process by which water moves through a plant, from the roots to the leaves, and is then released into the air as water vapor?', 'Respiration', 'Photosynthesis', 'Transpiration', 'Evaporation', 'Transpiration'),
                ('Science', 'Hard', 'Which scientist is credited with the discovery of the principle of buoyancy, which explains why objects float or sink in fluids?', 'Galileo Galilei', 'Archimedes', 'Isaac Newton', 'Albert Einstein', 'Archimedes'),
                
                # History - Easy
                ('History', 'Easy', 'Who was the first President of the United States?', 'Thomas Jefferson', 'George Washington', 'Abraham Lincoln', 'John Adams', 'George Washington'),
                ('History', 'Easy', 'In which year did World War II end?', '1943', '1944', '1945', '1946', '1945'),
                
                # History - Medium
                ('History', 'Medium', 'Which empire was ruled by Genghis Khan?', 'Roman Empire', 'Byzantine Empire', 'Mongol Empire', 'Ottoman Empire', 'Mongol Empire'),
                ('History', 'Medium', 'The Great Depression began in which year?', '1919', '1929', '1939', '1949', '1929'),
                
                # Geography - Easy
                ('Geography', 'Easy', 'What is the capital of France?', 'Berlin', 'London', 'Paris', 'Rome', 'Paris'),
                ('Geography', 'Easy', 'Which is the largest ocean on Earth?', 'Atlantic', 'Indian', 'Arctic', 'Pacific', 'Pacific'),
                
                #Geography - Medium
                ('Geography', 'Medium', 'What is the largest country in the world?', 'China', 'India', 'Russia', 'United States', 'Russia'),
                ('Geography', 'Medium', 'What is the longest river in the world?', 'Amazon River', 'Nile River', 'Yangtze River', 'Mississippi River', 'Nile River'),
                
                #Literature - Easy
                ('Literature', 'Easy', 'What did Cinderella lose at the ball?', 'A shoe', 'A hat', 'A glove', 'A necklace', 'A shoe'),
                ('Literature', 'Easy', 'What did Goldilocks break in the bears house?', 'A chair', 'A bed', 'A table', 'All of the above', 'All of the above'),
                ('Literature', 'Easy', 'What is the name of Snow Whites friends who help her?', 'The Seven Dwarfs', 'The Three Bears', 'The Little Pigs', 'The Ugly Stepsisters', 'The Seven Dwarfs'),
                
                # Literature - Medium
                ('Literature', 'Medium', 'Who wrote the book "Alice in Wonderland"?', 'J.K. Rowling', 'C.S. Lewis', 'Lewis Carroll', 'Dr. Seuss', 'Lewis Carroll'),
                ('Literature', 'Medium', 'What is the name of the main character in "The Wizard of Oz"?', 'Dorothy', 'Alice', 'Wendy', 'Tinker Bell', 'Dorothy'),
                ('Literature', 'Medium', 'Who wrote the book "Charlotts Web"?', 'Dr. Seuss', 'C.S. Lewis', 'J.K. Rowling', 'E.B. White', 'E.B. White'),
                 
                #Literature - Hard
                ('Literature', 'Hard', 'Who wrote "Pride and Prejudice"?', 'Charles Dickens', 'Jane Austen', 'Emily Brontë', 'Mark Twain', 'Jane Austen'),
                ('Literature', 'Hard', 'In which play would you find the character Hamlet?', 'Macbeth', 'Romeo and Juliet', 'Hamlet', 'Othello', 'Hamlet'),
            ]
            
            cursor_questions.executemany('INSERT INTO questions (subject, difficulty, question, option_a, option_b, option_c, option_d, correct_answer) VALUES (?, ?, ?, ?, ?, ?, ?, ?)', sample_questions)
        
        conn.commit()
        conn.close()
        conn_questions.commit()
        conn_questions.close()
        
    def create_login_interface(self):
        """Create the login interface"""
        self.main_container = tk.Frame(self.root, bg=self.colors["light"])
        self.main_container.place(relx=0, rely=0, relwidth=1, relheight=1)
        
        # Left side main tagline egc.
        self.branding_frame = tk.Frame(self.main_container, bg=self.colors["primary"])
        self.branding_frame.place(relx=0, rely=0, relwidth=0.4, relheight=1)
        
        # project name
        logo_label = tk.Label(self.branding_frame, text="QUIZLYTICS", 
                             font=("Arial", 28, "bold"), 
                             fg=self.colors["light"], 
                             bg=self.colors["primary"])
        logo_label.pack(pady=(120, 20))
        
        tagline = tk.Label(self.branding_frame, 
                          text="Test your knowledge.\nChallenge your mind.", 
                          font=("Arial", 14), 
                          fg=self.colors["light"], 
                          bg=self.colors["primary"],
                          justify=tk.CENTER)
        tagline.pack(pady=10)
        
        self.form_frame = tk.Frame(self.main_container, bg=self.colors["light"])
        self.form_frame.place(relx=0.4, rely=0, relwidth=0.6, relheight=1)
        
        self.show_login_form()
    
    def show_login_form(self):
        for widget in self.form_frame.winfo_children():
            widget.destroy()
        
        title = tk.Label(self.form_frame, text="Sign In", 
                        font=("Arial", 22, "bold"), 
                        fg=self.colors["dark"], 
                        bg=self.colors["light"])
        title.pack(pady=(100, 30))
        
        # Form container
        form = tk.Frame(self.form_frame, bg=self.colors["light"])
        form.pack(fill=tk.BOTH, padx=50)
        
        # Email field
        email_label = tk.Label(form, text="Email", 
                        font=("Arial", 12), 
                              fg=self.colors["dark"], 
                              bg=self.colors["light"],
                              anchor="w")
        email_label.pack(fill=tk.X, pady=(0, 5))
        
        self.email_var = tk.StringVar()
        email_entry = tk.Entry(form, 
                        textvariable=self.email_var,
                              font=("Arial", 12),
                              relief=tk.SOLID,
                              bd=1)
        email_entry.pack(fill=tk.X, pady=(0, 15), ipady=5)
        
        # Password field
        password_label = tk.Label(form, text="Password", 
                                 font=("Arial", 12), 
                                 fg=self.colors["dark"], 
                                 bg=self.colors["light"],
                                 anchor="w")
        password_label.pack(fill=tk.X, pady=(0, 5))
        
        self.password_var = tk.StringVar()
        password_entry = tk.Entry(form, 
                                 textvariable=self.password_var,
                                 font=("Arial", 12),
                                 relief=tk.SOLID,
                                 bd=1,
                                 show="•")
        password_entry.pack(fill=tk.X, pady=(0, 20), ipady=5)
        
        # Login button
        login_btn = tk.Button(form, text="Sign In", 
                             bg=self.colors["primary"], 
                             fg=self.colors["light"],
                             font=("Arial", 12, "bold"),
                             relief=tk.FLAT,
                             command=self.login,
                             cursor="hand2",
                             padx=10, pady=8)
        login_btn.pack(fill=tk.X, pady=10)
        
        # Sign up link
        signup_frame = tk.Frame(form, bg=self.colors["light"])
        signup_frame.pack(fill=tk.X, pady=20)

        signup_label = tk.Label(signup_frame, text="Don't have an account? ", 
                               font=("Arial", 10), 
                               fg=self.colors["dark"], 
                               bg=self.colors["light"])
        signup_label.pack(side=tk.LEFT)
        
        signup_link = tk.Label(signup_frame, text="Sign Up", 
                              font=("Arial", 10, "bold"), 
                              fg=self.colors["primary"], 
                              bg=self.colors["light"],
                              cursor="hand2")
        signup_link.pack(side=tk.LEFT)
        signup_link.bind("<Button-1>", lambda e: self.show_signup_form())
    
    def show_signup_form(self):
        # Clear previous widgets
        for widget in self.form_frame.winfo_children():
            widget.destroy()
        
        # Form title
        title = tk.Label(self.form_frame, text="Create Account", 
                        font=("Arial", 22, "bold"), 
                        fg=self.colors["dark"], 
                        bg=self.colors["light"])
        title.pack(pady=(60, 30))
        
        # Form container
        form = tk.Frame(self.form_frame, bg=self.colors["light"])
        form.pack(fill=tk.BOTH, padx=50)
        
        # Name field
        name_label = tk.Label(form, text="Full Name", 
                             font=("Arial", 12), 
                             fg=self.colors["dark"], 
                             bg=self.colors["light"],
                             anchor="w")
        name_label.pack(fill=tk.X, pady=(0, 5))
        
        self.name_var = tk.StringVar()
        name_entry = tk.Entry(form, 
                             textvariable=self.name_var,
                             font=("Arial", 12),
                             relief=tk.SOLID,
                             bd=1)
        name_entry.pack(fill=tk.X, pady=(0, 15), ipady=5)
        
        # Email field
        email_label = tk.Label(form, text="Email", 
                              font=("Arial", 12), 
                              fg=self.colors["dark"], 
                              bg=self.colors["light"],
                              anchor="w")
        email_label.pack(fill=tk.X, pady=(0, 5))
        
        self.email_var = tk.StringVar()
        email_entry = tk.Entry(form, 
                              textvariable=self.email_var,
                              font=("Arial", 12),
                              relief=tk.SOLID,
                              bd=1)
        email_entry.pack(fill=tk.X, pady=(0, 15), ipady=5)
        
        # Password field
        password_label = tk.Label(form, text="Password", 
                                 font=("Arial", 12), 
                                 fg=self.colors["dark"], 
                                 bg=self.colors["light"],
                                 anchor="w")
        password_label.pack(fill=tk.X, pady=(0, 5))
        
        self.password_var = tk.StringVar()
        password_entry = tk.Entry(form, 
                                 textvariable=self.password_var,
                                 font=("Arial", 12),
                                 relief=tk.SOLID,
                                 bd=1,
                                 show="•")
        password_entry.pack(fill=tk.X, pady=(0, 15), ipady=5)
        
        # Confirm Password field
        confirm_label = tk.Label(form, text="Confirm Password", 
                                font=("Arial", 12), 
                                fg=self.colors["dark"], 
                                bg=self.colors["light"],
                                anchor="w")
        confirm_label.pack(fill=tk.X, pady=(0, 5))
        
        self.confirm_password_var = tk.StringVar()
        confirm_entry = tk.Entry(form, 
                                textvariable=self.confirm_password_var,
                                font=("Arial", 12),
                                relief=tk.SOLID,
                                bd=1,
                                show="•")
        confirm_entry.pack(fill=tk.X, pady=(0, 20), ipady=5)
        
        # Sign up button
        signup_btn = tk.Button(form, text="Sign Up", 
                              bg=self.colors["primary"], 
                              fg=self.colors["light"],
                              font=("Arial", 12, "bold"),
                              relief=tk.FLAT,
                              command=self.signup,
                              cursor="hand2",
                              padx=10, pady=8)
        signup_btn.pack(fill=tk.X, pady=10)
        
        # Login link
        login_frame = tk.Frame(form, bg=self.colors["light"])
        login_frame.pack(fill=tk.X, pady=20)
        
        login_label = tk.Label(login_frame, text="Already have an account? ", 
                              font=("Arial", 10), 
                              fg=self.colors["dark"], 
                              bg=self.colors["light"])
        login_label.pack(side=tk.LEFT)
        
        login_link = tk.Label(login_frame, text="Sign In", 
                             font=("Arial", 10, "bold"), 
                             fg=self.colors["primary"], 
                             bg=self.colors["light"],
                             cursor="hand2")
        login_link.pack(side=tk.LEFT)
        login_link.bind("<Button-1>", lambda e: self.show_login_form())
    
    def hash_password(self, password):
        return hashlib.sha256(password.encode()).hexdigest()
    
    def validate_email(self, email):
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email)
    
    def signup(self):
        name = self.name_var.get().strip()
        email = self.email_var.get().strip()
        password = self.password_var.get()
        confirm_password = self.confirm_password_var.get()
        
        # Validate inputs
        if not name or not email or not password or not confirm_password:
            messagebox.showerror("Signup Error", "All fields are required.")
            return
        
        if len(name) < 3:
            messagebox.showerror("Signup Error", "Name should be at least 3 characters.")
            return
        
        if not self.validate_email(email):
            messagebox.showerror("Signup Error", "Please enter a valid email address.")
            return
        
        if len(password) < 6:
            messagebox.showerror("Signup Error", "Password should be at least 6 characters.")
            return
        
        if password != confirm_password:
            messagebox.showerror("Signup Error", "Passwords do not match.")
            return
        
        # Hash the password
        hashed_password = self.hash_password(password)
        
        # Get current date
        signup_date = datetime.now().strftime("%Y-%m-%d")
        
        try:
            # Connect to database
            conn = sqlite3.connect('data/quizlytics.db')
            cursor = conn.cursor()
            
            # Check if email already exists
            cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
            if cursor.fetchone():
                messagebox.showerror("Signup Error", "Email already registered. Please use a different email.")
                conn.close()
                return
            
            # Insert the new user
            cursor.execute(
                "INSERT INTO users (name, email, password, signup_date) VALUES (?, ?, ?, ?)",
                (name, email, hashed_password, signup_date)
            )
            
            conn.commit()
            conn.close()
            
            messagebox.showinfo("Signup Success", "Account created successfully! Please sign in.")
            self.show_login_form()
            
        except sqlite3.Error as e:
            messagebox.showerror("Database Error", f"An error occurred 444: {e}")
    
    def login(self):
        """Handle login process"""
        email = self.email_var.get().strip()
        password = self.password_var.get()
        
        # Validate inputs
        if not email or not password:
            messagebox.showerror("Login Error", "Email and password are required.")
            return
        
        # Hash the password
        hashed_password = self.hash_password(password)
        
        try:
            # Connect to database
            conn = sqlite3.connect('data/quizlytics.db')
            cursor = conn.cursor()
            
            # Check if user exists
            cursor.execute("SELECT id, name FROM users WHERE email = ? AND password = ?", 
                         (email, hashed_password))
            user = cursor.fetchone()
            
            conn.close()
            
            if user:
                user_id, user_name = user
                messagebox.showinfo("Login Success", f"Welcome back, {user_name}!")
                self.open_dashboard(user_id, user_name, email)
            else:
                messagebox.showerror("Login Error", "Invalid email or password.")
                
        except sqlite3.Error as e:
            messagebox.showerror("Database Error", f"An error occurred 479: {e}")
    
    def open_dashboard(self, user_id, username, email):
        """Open the dashboard after successful login"""
        self.root.withdraw()  # Hide the login window
        
        # Create a new window for the dashboard
        dashboard_root = tk.Toplevel(self.root)
        dashboard_root.protocol("WM_DELETE_WINDOW", lambda: self.on_dashboard_close(dashboard_root))
        
        # Pass user info to dashboard
        # Assuming QuizlyticsDashboard is imported from your existing module
        user_data = {
            "id": user_id,
            "username": username,
            "email": email
        }
        
        # Import the dashboard class here to avoid circular imports
        from dashboard import QuizlyticsDashboard
        
        # Create the dashboard instance
        dashboard = QuizlyticsDashboard(dashboard_root, user_data)
    
    def on_dashboard_close(self, dashboard_window):
        """Handle dashboard window close event"""
        dashboard_window.destroy()
        self.root.deiconify()  # Show the login window again

if __name__ == "__main__":
    root = tk.Tk()
    app = QuizlyticsAuth(root)
    root.mainloop()