import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import datetime
import time
import threading
from home_tab import initialize_home_tab
from analysis_tab import initialize_analysis_tab

class QuizlyticsDashboard:
    def __init__(self, root, user_data=None):
        self.root = root
        self.root.title("Quizlytics Dashboard")
        self.root.geometry("1000x600")
        self.root.minsize(800, 500)
        
        # Set color scheme
        self.colors = {
            "primary": "#4a6cd4",      # Blue
            "secondary": "#f9a826",    # Orange/Yellow
            "accent1": "#ff5e7d",      # Pink
            "accent2": "#4cd97b",      # Green
            "accent3": "#9c6ade",      # Purple
            "light": "#f5f7fa",        # Light gray/white
            "dark": "#2d3748",         # Dark gray
        }
        
        # User data
        if user_data:
            self.user_data = user_data
        else:
            # Default user data for testing
            self.user_data = {
                "id": 0,
                "username": "Test User",
                "email": "test@example.com"
            }
        
        # Fetch user stats from database if available
        self.fetch_user_stats()
        
        # Fetch available subjects and difficulty levels
        self.subjects = []
        self.difficulty_levels = []
        self.fetch_quiz_metadata()
        
        # Create widgets
        self.create_dashboard()
        
    def fetch_user_stats(self):
        """Fetch user statistics from database"""
        try:
            # Connect to database
            conn = sqlite3.connect('data/quizlytics.db')
            cursor = conn.cursor()
            
            # Get user's join date
            cursor.execute("SELECT signup_date FROM users WHERE id = ?", (self.user_data.get('id'),))
            result = cursor.fetchone()
            join_date = result[0] if result else "Unknown"
            
            
            self.current_user = {
                "username": self.user_data.get('username'),
                "quizzes_taken": 0,  
                "avg_score": 0.0,    
                "rank": "Beginner",  
                "joined": join_date
            }
            
            conn.close()
            
        except sqlite3.Error:
            # Fallback to default values if database fails
            self.current_user = {
                "username": self.user_data.get('username'),
                "quizzes_taken": 0,
                "avg_score": 0.0,
                "rank": "Beginner",
                "joined": "Today"
            }
    
    def fetch_quiz_metadata(self):
        """Fetch available subjects and difficulty levels from database"""
        try:
            # Connect to database
            conn = sqlite3.connect('data/quizlytics.db')######################
            cursor = conn.cursor()
            
            # Get unique subjects
            cursor.execute("SELECT DISTINCT subject FROM questions ORDER BY subject")
            self.subjects = [row[0] for row in cursor.fetchall()]
            
            # Get unique difficulty levels
            cursor.execute("SELECT DISTINCT difficulty FROM questions ORDER BY CASE " +
                          "WHEN difficulty = 'Easy' THEN 1 " +
                          "WHEN difficulty = 'Medium' THEN 2 " +
                          "WHEN difficulty = 'Hard' THEN 3 " +
                          "WHEN difficulty = 'Expert' THEN 4 " +
                          "ELSE 5 END")
            self.difficulty_levels = [row[0] for row in cursor.fetchall()]
            
            conn.close()
            
        except sqlite3.Error:
            # Fallback to default values if database fails
            self.subjects = ["Mathematics", "Science", "History", "Geography", "Literature"]
            self.difficulty_levels = ["Easy", "Medium", "Hard", "Expert"]
        
    def create_dashboard(self): #rakhvanu
        """Create the entire dashboard interface"""
        # Main frame
        self.main_frame = tk.Frame(self.root, bg=self.colors["light"])
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Create the header
        self.create_header()
        
        # Create content placeholder
        self.content_frame = tk.Frame(self.main_frame, bg=self.colors["light"])
        self.content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Create some placeholder content
        self.create_placeholder_content()
        
    def create_header(self):  #horizontal blue stuff at top
        """Create the header section with welcome message and profile options"""
        # Header frame
        self.header_frame = tk.Frame(self.main_frame, bg=self.colors["primary"], height=70)
        self.header_frame.pack(fill=tk.X)
        
        # App logo/name
        logo_frame = tk.Frame(self.header_frame, bg=self.colors["primary"])
        logo_frame.pack(side=tk.LEFT, padx=20)
        
        app_name = tk.Label(logo_frame, text="QUIZLYTICS", 
                            font=("Arial", 18, "bold"), 
                            fg=self.colors["light"], 
                            bg=self.colors["primary"])
        app_name.pack(side=tk.LEFT)
        
        # Welcome message
        welcome_msg = tk.Label(self.header_frame, 
                              text=f"Welcome, {self.current_user['username']}!", 
                              font=("Arial", 14), 
                              fg=self.colors["light"], 
                              bg=self.colors["primary"])
        welcome_msg.pack(side=tk.LEFT, padx=20)
        
        # Right side of header
        header_right = tk.Frame(self.header_frame, bg=self.colors["primary"])
        header_right.pack(side=tk.RIGHT, padx=20)
        
        # Logout button
        logout_btn = tk.Button(header_right, text="Logout", 
                              bg=self.colors["accent1"], 
                              fg=self.colors["light"],
                              font=("Arial", 10, "bold"),
                              command=self.logout,
                              relief=tk.RAISED,
                              padx=10, pady=5)
        logout_btn.pack(side=tk.RIGHT, padx=10)
        
        # Profile button
        profile_frame = tk.Frame(header_right, bg=self.colors["primary"], cursor="hand2")
        profile_frame.pack(side=tk.RIGHT)
        
        # Create a circle as a profile icon
        profile_canvas = tk.Canvas(profile_frame, width=40, height=40, 
                                  bg=self.colors["primary"], 
                                  highlightthickness=0)
        profile_canvas.pack(side=tk.LEFT)
        
        # Draw profile icon (circle with initials)
        profile_canvas.create_oval(5, 5, 35, 35, fill=self.colors["secondary"], outline="")
        profile_canvas.create_text(20, 20, text=self.current_user["username"][0].upper(), 
                                 fill=self.colors["dark"], font=("Arial", 14, "bold"))
        
        # Bind click events to show profile menu
        profile_canvas.bind("<Button-1>", self.show_profile_menu)
        
        # Add current date/time
        now = datetime.now()
        date_str = now.strftime("%B %d, %Y")
        date_label = tk.Label(header_right, text=date_str, 
                             font=("Arial", 10),
                             fg=self.colors["light"],
                             bg=self.colors["primary"])
        date_label.pack(side=tk.RIGHT, padx=15)
        
    def show_profile_menu(self, event=None):
        """Display the profile information in a popup"""
        self.profile_menu = tk.Toplevel(self.root)
        self.profile_menu.title("User Profile")
        self.profile_menu.geometry("300x250")
        self.profile_menu.configure(bg=self.colors["light"])
        
        # Make it a modal dialog
        self.profile_menu.transient(self.root)
        self.profile_menu.grab_set()
        
        x = self.root.winfo_x() + (self.root.winfo_width() // 2) - (300 // 2)
        y = self.root.winfo_y() + (self.root.winfo_height() // 2) - (250 // 2)
        self.profile_menu.geometry(f"300x250+{x}+{y}")
        
        # Create profile info
        tk.Label(self.profile_menu, 
                text=f"Profile: {self.current_user['username']}", 
                font=("Arial", 14, "bold"),
                bg=self.colors["light"],
                fg=self.colors["dark"]).pack(pady=(15, 5))
        
        # Display user stats
        info_frame = tk.Frame(self.profile_menu, bg=self.colors["light"])
        info_frame.pack(fill=tk.BOTH, expand=True, padx=20)
        
        stats = [
            ("Current Rank:", self.current_user["rank"]),
            ("Joined:", self.current_user["joined"])
        ]
        
        for i, (label, value) in enumerate(stats):
            tk.Label(info_frame, text=label, 
                    font=("Arial", 11, "bold"),
                    bg=self.colors["light"],
                    fg=self.colors["dark"],
                    anchor="w").grid(row=i, column=0, sticky="w", pady=5)
            
            tk.Label(info_frame, text=str(value), 
                    font=("Arial", 11),
                    bg=self.colors["light"],
                    fg=self.colors["dark"],
                    anchor="w").grid(row=i, column=1, sticky="w", padx=10, pady=5)
        
        # Close button
        tk.Button(self.profile_menu, text="Close", 
                 command=self.profile_menu.destroy,
                 bg=self.colors["primary"],
                 fg=self.colors["light"],
                 padx=20).pack(pady=15)
    
    def logout(self):
        """Handle logout"""
        response = messagebox.askyesno("Confirm Logout", "Are you sure you want to logout?")
        if response:
            # Here you would implement actual logout functionality
            # For now, we'll just close the application
            self.root.destroy()
    
    def create_placeholder_content(self):
        """Create the main dashboard content"""
        # Create a three-column layout
        left_col = tk.Frame(self.content_frame, bg=self.colors["light"], width=250)
        left_col.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        left_col.pack_propagate(False)  # Maintain width
        
        right_main = tk.Frame(self.content_frame, bg=self.colors["light"])
        right_main.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Create left sidebar with quick actions
        self.create_sidebar(left_col)
        
        # Create main content area with tabs
        self.create_tabbed_content(right_main)
    
    def create_sidebar(self, parent):
        """Create sidebar with quick actions"""
        # Section title
        tk.Label(parent, text="QUICK ACTIONS", 
                font=("Arial", 12, "bold"),
                fg=self.colors["dark"],
                bg=self.colors["light"]).pack(anchor="w", pady=(0, 10))
        
        # Quick action buttons
        actions = [
            ("Start New Quiz", self.start_new_quiz, self.colors["accent2"]),
        ]
        
        for text, command, color in actions:
            btn = tk.Button(parent, text=text, 
                           bg=color,
                           fg=self.colors["light"],
                           font=("Arial", 11, "bold"),
                           command=command,
                           relief=tk.RAISED,
                           width=20,
                           padx=5, pady=8)
            btn.pack(fill=tk.X, pady=5)
        
        # Add separator
        ttk.Separator(parent, orient="horizontal").pack(fill=tk.X, pady=15)
        
        # Recent activity section
        tk.Label(parent, text="ABOUT US", 
                font=("Arial", 12, "bold"),
                fg=self.colors["dark"],
                bg=self.colors["light"]).pack(anchor="w", pady=(0, 10))
        
        # Placeholder for recent activity
        # In a real app, this would be fetched from database
        activities = [
            "At Quizlytics, we're passionate about making learning fun and engaging. Our mission is to create an exciting platform where users can test their knowledge, challenge friends, and discover new interests. With a vast library of quizzes across various categories, we aim to provide an enjoyable experience that's both entertaining and educational",
            "Join Us!Download Quizlytics today and start exploring the world of quizzes. Whether you're a trivia buff or just looking for a fun way to spend your time, we invite you to be part of our vibrant community.",
            
        ]
        
        for activity in activities:
            frame = tk.Frame(parent, bg=self.colors["light"], padx=5, pady=5)
            frame.pack(fill=tk.X, pady=2)
            
            tk.Label(frame, text="•", 
                    font=("Arial", 14),
                    fg=self.colors["primary"],
                    bg=self.colors["light"]).pack(side=tk.LEFT)
            
            tk.Label(frame, text=activity, 
                    font=("Arial", 10),
                    fg=self.colors["dark"],
                    bg=self.colors["light"],
                    anchor="w",
                    wraplength=220).pack(side=tk.LEFT, padx=5)
       
    def create_tabbed_content(self, parent):
        """Create tabbed interface for main content"""
        # Create notebook for tabs
        self.notebook = ttk.Notebook(parent)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        # Define tab style
        style = ttk.Style()
        style.configure("TNotebook", background=self.colors["light"])
        style.configure("TNotebook.Tab", padding=[15, 5], font=("Arial", 11))

        # Darker text when selected
        style.map("TNotebook.Tab", 
                background=[("selected", self.colors["primary"])],
                foreground=[("selected", "#222222"),("!selected", "#555555")])       
        
        # Import the home tab function at the top of your file
        from home_tab import initialize_home_tab
        
        # Import the new analysis tab function
        from analysis_tab import initialize_analysis_tab
        
        # Use the home_tab function instead of creating a basic frame
        self.home_tab = initialize_home_tab(self.notebook, self.user_data)
        
        # Use the analysis_tab function for analytics - pass user_data
        self.analytics_tab = initialize_analysis_tab(self.notebook, self.user_data)
        
        from settings_tab import initialize_settings_tab  # <-- Fix here

    
        # Create settings tab normally
        self.settings_tab = initialize_settings_tab(self.notebook, self.user_data)  # <-- Fix here

    # Event handlers for buttons
    def start_new_quiz(self):
        """Handle start new quiz action by showing quiz setup options"""
        # Create a dialog for quiz setup
        self.quiz_setup_dialog = tk.Toplevel(self.root)
        self.quiz_setup_dialog.title("Quiz Setup")
        self.quiz_setup_dialog.geometry("400x350")
        self.quiz_setup_dialog.configure(bg=self.colors["light"])
        
        # Make it modal
        self.quiz_setup_dialog.transient(self.root)
        self.quiz_setup_dialog.grab_set()
        
        # Center the window
        x = self.root.winfo_x() + (self.root.winfo_width() // 2) - (400 // 2)
        y = self.root.winfo_y() + (self.root.winfo_height() // 2) - (350 // 2)
        self.quiz_setup_dialog.geometry(f"400x350+{x}+{y}")
        
        # Title
        tk.Label(self.quiz_setup_dialog, text="Start a New Quiz", 
                font=("Arial", 16, "bold"),
                fg=self.colors["dark"],
                bg=self.colors["light"]).pack(pady=(20, 30))
        
        # Subject selection
        subject_frame = tk.Frame(self.quiz_setup_dialog, bg=self.colors["light"])
        subject_frame.pack(fill=tk.X, padx=30, pady=10)
        
        tk.Label(subject_frame, text="Select Subject:", 
                font=("Arial", 12, "bold"),
                fg=self.colors["dark"],
                bg=self.colors["light"]).pack(anchor="w")
        
        self.subject_var = tk.StringVar()
        subject_menu = ttk.Combobox(subject_frame, textvariable=self.subject_var,
                                   values=self.subjects,
                                   width=30)
        subject_menu.pack(pady=5, fill=tk.X)
        subject_menu.current(0) if self.subjects else None
        
        # Difficulty selection
        difficulty_frame = tk.Frame(self.quiz_setup_dialog, bg=self.colors["light"])
        difficulty_frame.pack(fill=tk.X, padx=30, pady=10)
        
        tk.Label(difficulty_frame, text="Select Difficulty:", 
                font=("Arial", 12, "bold"),
                fg=self.colors["dark"],
                bg=self.colors["light"]).pack(anchor="w")
        
        # Use radio buttons for difficulty
        self.difficulty_var = tk.StringVar(value=self.difficulty_levels[0] if self.difficulty_levels else "Easy")
        
        radio_frame = tk.Frame(difficulty_frame, bg=self.colors["light"])
        radio_frame.pack(fill=tk.X, pady=5)
        
        for difficulty in self.difficulty_levels:
            tk.Radiobutton(radio_frame, text=difficulty, 
                          variable=self.difficulty_var, 
                          value=difficulty,
                          bg=self.colors["light"],
                          fg=self.colors["dark"]).pack(side=tk.LEFT, padx=10)
        
        # Action buttons
        button_frame = tk.Frame(self.quiz_setup_dialog, bg=self.colors["light"])
        button_frame.pack(fill=tk.X, padx=30, pady=(30, 20))
        
        tk.Button(button_frame, text="Cancel", 
                 bg=self.colors["light"],
                 fg=self.colors["dark"],
                 command=self.quiz_setup_dialog.destroy,
                 padx=20, pady=8).pack(side=tk.LEFT, padx=(0, 10))
        
        tk.Button(button_frame, text="Start Quiz", 
                 bg=self.colors["accent2"],
                 fg=self.colors["light"],
                 font=("Arial", 12, "bold"),
                 command=self.begin_quiz,
                 padx=20, pady=8).pack(side=tk.LEFT)
    
    def begin_quiz(self):
        """Start fetching questions from the database based on selected options"""
        subject = self.subject_var.get()
        difficulty = self.difficulty_var.get()
        
        # Close the setup dialog
        self.quiz_setup_dialog.destroy()
        
        # Start the quiz with selected options
        self.load_quiz_questions(subject, difficulty)
    
    def load_quiz_questions(self, subject, difficulty):
        """Load questions from database based on subject and difficulty"""
        try:
            # Connect to database
            conn = sqlite3.connect('data/quizlytics.db')  #################################
            cursor = conn.cursor()
            
            # Get questions matching criteria
            cursor.execute(
                "SELECT id, question, option_a, option_b, option_c, option_d, correct_answer " +
                "FROM questions WHERE subject = ? AND difficulty = ? ORDER BY RANDOM() LIMIT 10",
                (subject, difficulty)
            )
            
            questions = cursor.fetchall()
            conn.close()
            
            if not questions:
                messagebox.showinfo("No Questions", 
                                   f"No questions found for {subject} at {difficulty} difficulty level.")
                return
            
            # Start the quiz with these questions
            self.start_quiz_with_questions(questions, subject, difficulty)
            
        except sqlite3.Error as e:
            messagebox.showerror("Database Error", f"Error fetching questions: {e}")
    
    def start_quiz_with_questions(self, questions, subject, difficulty):
        """Display the quiz interface with fetched questions"""
        # Create a new window for the quiz
        self.quiz_window = tk.Toplevel(self.root)
        self.quiz_window.title(f"{subject} Quiz - {difficulty}")
        self.quiz_window.geometry("800x600")
        self.quiz_window.configure(bg=self.colors["light"])
        
        # Make it modal
        self.quiz_window.transient(self.root)
        self.quiz_window.grab_set()
        
        # Store quiz data
        self.current_quiz = {
            "questions": questions,
            "subject": subject,
            "difficulty": difficulty,
            "current_index": 0,
            "answers": [None] * len(questions),
            "start_time": time.time(),
            "timer_running": True
        }
        
        # Create quiz UI
        self.create_quiz_interface()
        
        # Start timer
        self.update_quiz_timer()
    
    def create_quiz_interface(self):
        """Create the UI for displaying quiz questions"""
        # Main container
        main_frame = tk.Frame(self.quiz_window, bg=self.colors["light"])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Header with subject and difficulty
        header_frame = tk.Frame(main_frame, bg=self.colors["primary"], height=50)
        header_frame.pack(fill=tk.X)
        
        tk.Label(header_frame, 
                text=f"{self.current_quiz['subject']} - {self.current_quiz['difficulty']}", 
                font=("Arial", 14, "bold"),
                fg=self.colors["light"],
                bg=self.colors["primary"]).pack(side=tk.LEFT, padx=20, pady=10)
        
        # Timer display
        self.timer_label = tk.Label(header_frame, 
                                  text="Time: 00:00", 
                                  font=("Arial", 14),
                                  fg=self.colors["light"],
                                  bg=self.colors["primary"])
        self.timer_label.pack(side=tk.RIGHT, padx=20, pady=10)
        
        # Progress indicator
        progress_frame = tk.Frame(main_frame, bg=self.colors["light"])
        progress_frame.pack(fill=tk.X, pady=10)
        
        total_questions = len(self.current_quiz["questions"])
        self.progress_label = tk.Label(progress_frame, 
                                     text=f"Question 1 of {total_questions}", 
                                     font=("Arial", 12),
                                     fg=self.colors["dark"],
                                     bg=self.colors["light"])
        self.progress_label.pack(side=tk.LEFT)
        
        # Question display
        question_frame = tk.Frame(main_frame, bg=self.colors["light"], pady=10)
        question_frame.pack(fill=tk.BOTH, expand=True)
        
        # Question text
        self.question_text = tk.Label(question_frame, 
                                    text="", 
                                    font=("Arial", 14),
                                    fg=self.colors["dark"],
                                    bg=self.colors["light"],
                                    wraplength=700,
                                    justify=tk.LEFT)
        self.question_text.pack(anchor="w", pady=(0, 20))
        
        # Options frame
        self.options_frame = tk.Frame(question_frame, bg=self.colors["light"])
        self.options_frame.pack(fill=tk.X)
        
        # Option variable
        self.selected_option = tk.StringVar()
        
        # Navigation buttons
        nav_frame = tk.Frame(main_frame, bg=self.colors["light"])
        nav_frame.pack(fill=tk.X, pady=20)
        
        self.prev_button = tk.Button(nav_frame, text="Previous", 
                                   bg=self.colors["primary"],
                                   fg=self.colors["light"],
                                   command=self.show_previous_question,
                                   state=tk.DISABLED,
                                   padx=15, pady=5)
        self.prev_button.pack(side=tk.LEFT)
        
        self.next_button = tk.Button(nav_frame, text="Next", 
                                   bg=self.colors["primary"],
                                   fg=self.colors["light"],
                                   command=self.show_next_question,
                                   padx=15, pady=5)
        self.next_button.pack(side=tk.LEFT, padx=10)
        
        # Submit button (initially hidden)
        self.submit_button = tk.Button(nav_frame, text="Submit Quiz", 
                                     bg=self.colors["accent2"],
                                     fg=self.colors["light"],
                                     font=("Arial", 12, "bold"),
                                     command=self.submit_quiz,
                                     padx=15, pady=5)
        self.submit_button.pack(side=tk.RIGHT)
        self.submit_button.pack_forget()  # Hide initially
        
        # Display first question
        self.display_current_question()
    
    def display_current_question(self):
        """Display the current question and options"""
        current_idx = self.current_quiz["current_index"]
        question_data = self.current_quiz["questions"][current_idx]
        
        # Update progress indicator
        total_questions = len(self.current_quiz["questions"])
        self.progress_label.config(text=f"Question {current_idx + 1} of {total_questions}")
        
        # Update question text
        self.question_text.config(text=question_data[1])  # question text is at index 1
        
        # Clear previous options
        for widget in self.options_frame.winfo_children():
            widget.destroy()
        
        # Set the selected option value if previously answered
        saved_answer = self.current_quiz["answers"][current_idx]
        self.selected_option.set(saved_answer if saved_answer else "")
        
        # Add option radio buttons
        options = [
            ("A", question_data[2]),  # option_a
            ("B", question_data[3]),  # option_b
            ("C", question_data[4]),  # option_c
            ("D", question_data[5])   # option_d
        ]
        
        for i, (option_key, option_text) in enumerate(options):
            option_frame = tk.Frame(self.options_frame, bg=self.colors["light"], pady=5)
            option_frame.pack(fill=tk.X)
            
            radio_btn = tk.Radiobutton(option_frame, 
                                      text=f"{option_key}. {option_text}", 
                                      variable=self.selected_option,
                                      value=option_key,
                                      bg=self.colors["light"],
                                      fg=self.colors["dark"],
                                      font=("Arial", 12),
                                      command=self.save_current_answer,
                                      wraplength=650,
                                      justify=tk.LEFT,
                                      anchor="w")
            radio_btn.pack(anchor="w")
        
        # Update navigation buttons
        self.prev_button.config(state=tk.NORMAL if current_idx > 0 else tk.DISABLED)
        
        # Show/hide next and submit buttons based on position
        if current_idx == total_questions - 1:
            self.next_button.pack_forget()
            self.submit_button.pack(side=tk.RIGHT)
        else:
            self.submit_button.pack_forget()
            self.next_button.pack(side=tk.LEFT, padx=10)
    
    def save_current_answer(self):
        """Save the currently selected answer"""
        current_idx = self.current_quiz["current_index"]
        self.current_quiz["answers"][current_idx] = self.selected_option.get()
    
    def show_previous_question(self):
        """Show the previous question"""
        self.save_current_answer()
        self.current_quiz["current_index"] -= 1
        self.display_current_question()
    
    def show_next_question(self):
        """Show the next question"""
        self.save_current_answer()
        self.current_quiz["current_index"] += 1
        self.display_current_question()
    
    def update_quiz_timer(self):
        """Update the quiz timer display"""
        if not self.current_quiz["timer_running"]:
            return
        
        elapsed_time = int(time.time() - self.current_quiz["start_time"])
        minutes = elapsed_time // 60
        seconds = elapsed_time % 60
        
        self.timer_label.config(text=f"Time: {minutes:02d}:{seconds:02d}")
        
        # Schedule the next update
        self.quiz_window.after(1000, self.update_quiz_timer)
    
    def submit_quiz(self):
        """Submit the quiz and show results"""
        # Save the last answer if any
        self.save_current_answer()
        
        # Stop the timer
        self.current_quiz["timer_running"] = False
        
        # Ask for confirmation
        response = messagebox.askyesno("Submit Quiz", 
                                      "Are you sure you want to submit your quiz?")
        
        if not response:
            # Resume the timer
            self.current_quiz["timer_running"] = True
            self.update_quiz_timer()
            return
        
        # Calculate results
        self.calculate_and_show_results()
    
    def calculate_and_show_results(self):
        """Calculate quiz results and display them"""
        # Calculate score
        correct_count = 0
        total_questions = len(self.current_quiz["questions"])
        
        for i, question in enumerate(self.current_quiz["questions"]):
            user_answer = self.current_quiz["answers"][i]
            correct_answer = question[6]  # correct_answer is at index 6
            option_map = {
                        "A": question[2],
                        "B": question[3],
                        "C": question[4],
                        "D": question[5]
                        }
    
            user_answer = option_map.get(user_answer, None)  # Convert "A" -> actual value
            if user_answer == correct_answer:
                correct_count += 1
        
        score_percentage = (correct_count / total_questions) * 100
        
        # Calculate time taken
        total_time = int(time.time() - self.current_quiz["start_time"])
        minutes = total_time // 60
        seconds = total_time % 60
        time_taken = f"{minutes}m {seconds}s"
        
        # Clear quiz window
        for widget in self.quiz_window.winfo_children():
            widget.destroy()
        
        # Display results screen
        main_frame = tk.Frame(self.quiz_window, bg=self.colors["light"])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=30, pady=30)
        
        # Results header
        tk.Label(main_frame, text="Quiz Results", 
                font=("Arial", 20, "bold"),
                fg=self.colors["dark"],
                bg=self.colors["light"]).pack(pady=(0, 20))
        
        # Subject and difficulty info
        tk.Label(main_frame, 
                text=f"Subject: {self.current_quiz['subject']} | Difficulty: {self.current_quiz['difficulty']}", 
                font=("Arial", 14),
                fg=self.colors["dark"],
                bg=self.colors["light"]).pack(pady=(0, 30))
        
        # Score display
        score_color = self.colors["accent2"] if score_percentage >= 70 else self.colors["accent1"]
        
        score_frame = tk.Frame(main_frame, bg=self.colors["light"])
        score_frame.pack(fill=tk.X, pady=20)
        
        tk.Label(score_frame, text="Your Score:", 
                font=("Arial", 16, "bold"),
                fg=self.colors["dark"],
                bg=self.colors["light"]).pack(side=tk.LEFT)
        
        tk.Label(score_frame, text=f"{score_percentage:.1f}%", 
                font=("Arial", 16, "bold"),
                fg=score_color,
                bg=self.colors["light"]).pack(side=tk.LEFT, padx=10)
        
        # Stats frame
        stats_frame = tk.Frame(main_frame, bg=self.colors["light"], pady=20)
        stats_frame.pack(fill=tk.X)
        
        stats = [
            ("Correct Answers:", f"{correct_count} out of {total_questions}"),
            ("Incorrect Answers:", f"{total_questions - correct_count} out of {total_questions}"),
            ("Time Taken:", time_taken)
        ]
        
        for label, value in stats:
            row = tk.Frame(stats_frame, bg=self.colors["light"])
            row.pack(fill=tk.X, pady=5)
            
            tk.Label(row, text=label, 
                    font=("Arial", 14),
                    fg=self.colors["dark"],
                    bg=self.colors["light"],
                    width=20,
                    anchor="e").pack(side=tk.LEFT)
            
            tk.Label(row, text=value, 
                    font=("Arial", 14),
                    fg=self.colors["dark"],
                    bg=self.colors["light"]).pack(side=tk.LEFT, padx=10)
        
        # Action buttons
        button_frame = tk.Frame(main_frame, bg=self.colors["light"], pady=20)
        button_frame.pack(fill=tk.X)
        
        tk.Button(button_frame, text="Review Answers", 
                 bg=self.colors["primary"],
                 fg=self.colors["light"],
                 command=self.review_quiz_answers,
                 padx=15, pady=5).pack(side=tk.LEFT, padx=(0, 10))
        
        tk.Button(button_frame, text="Close", 
                 bg=self.colors["accent1"],
                 fg=self.colors["light"],
                 command=self.quiz_window.destroy,
                 padx=15, pady=5).pack(side=tk.LEFT)
        
        # Save results to database in a background thread
        threading.Thread(target=self.save_quiz_results, 
                         args=(correct_count, total_questions, total_time)).start()
    
    def review_quiz_answers(self):
        # Clear quiz window
        for widget in self.quiz_window.winfo_children():
            widget.destroy()
        
        # Create review UI
        main_frame = tk.Frame(self.quiz_window, bg=self.colors["light"])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Header
        tk.Label(main_frame, text="Quiz Review", 
                font=("Arial", 18, "bold"),
                fg=self.colors["dark"],
                bg=self.colors["light"]).pack(pady=(0, 20))
        
        # Create scrollable frame for questions
        canvas = tk.Canvas(main_frame, bg=self.colors["light"])
        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
        
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.bind('<Configure>', lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        
        review_frame = tk.Frame(canvas, bg=self.colors["light"])
        canvas.create_window((0, 0), window=review_frame, anchor="nw")
        
        # Add each question with answers
        for i, question in enumerate(self.current_quiz["questions"]):
            self.create_review_question(review_frame, i, question)
        
        # Close button
        button_frame = tk.Frame(main_frame, bg=self.colors["light"])
        button_frame.pack(fill=tk.X, pady=10)
        
        tk.Button(button_frame, text="Close Review", 
                 bg=self.colors["primary"],
                 fg=self.colors["light"],
                 command=self.quiz_window.destroy,
                 padx=20, pady=5).pack(pady=10)
    
    def create_review_question(self, parent, index, question_data):
        """Create a review panel for a single question"""
        question_frame = tk.Frame(parent, bg=self.colors["light"], 
                                padx=15, pady=15, relief=tk.RIDGE, bd=1)
        question_frame.pack(fill=tk.X, pady=10)
        
        # Question number and text
        tk.Label(question_frame, 
                text=f"Question {index + 1}: {question_data[1]}", 
                font=("Arial", 12, "bold"),
                fg=self.colors["dark"],
                bg=self.colors["light"],
                wraplength=700,
                justify=tk.LEFT).pack(anchor="w", pady=(0, 10))
        
        # Options mapping
        options = {
            "A": question_data[2],  
            "B": question_data[3],  
            "C": question_data[4],  
            "D": question_data[5]   
        }
        
        user_choice = self.current_quiz["answers"][index]  # "A", "B", "C", or "D"
        user_answer = options.get(user_choice, None)  # Convert "A" -> eni sacchi vslue
        correct_answer = question_data[6]  # saccho ans
        
        for option_key, option_text in options.items():
            option_frame = tk.Frame(question_frame, bg=self.colors["light"], pady=2)
            option_frame.pack(fill=tk.X)
            
            # red green set karvanu
            bg_color = self.colors["light"]
            if option_text == correct_answer:
                bg_color = "#d4edda"  
            elif option_text == user_answer and user_answer != correct_answer:
                bg_color = "#f8d7da"  
            
            option_label = tk.Label(option_frame, 
                                text=f"{option_key}. {option_text}", 
                                font=("Arial", 11),
                                fg=self.colors["dark"],
                                bg=bg_color,
                                wraplength=650,
                                justify=tk.LEFT,
                                anchor="w",
                                padx=5, pady=5)
            option_label.pack(anchor="w", fill=tk.X)
        
        result_text = "Correct!" if user_answer == correct_answer else f"Incorrect. Correct answer: {correct_answer}"
        result_color = self.colors["accent2"] if user_answer == correct_answer else self.colors["accent1"]
        
        tk.Label(question_frame, text=result_text, 
                font=("Arial", 11, "bold"),
                fg=result_color,
                bg=self.colors["light"]).pack(anchor="w", pady=(10, 0))

    
    def save_quiz_results(self, correct, total, time_taken):
        """Save quiz results to database"""
        try:
            conn = sqlite3.connect('data/quizlytics.db') 
            cursor = conn.cursor()
            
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
            
            cursor.execute('''
                INSERT INTO quiz_results (user_id, subject, difficulty, correct_answers, 
                                         total_questions, time_taken)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                self.user_data.get('id', 0),
                self.current_quiz['subject'],
                self.current_quiz['difficulty'],
                correct,
                total,
                time_taken
            ))
            
            conn.commit()
            conn.close()
            
        except sqlite3.Error as e:
            print(f"Error saving quiz results: {e}")
            
            
# if __name__ == "__main__":
#     root = tk.Tk()
#     app = QuizlyticsDashboard(root)
#     root.mainloop()