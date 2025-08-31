import sqlite3
import tkinter as tk
from tkinter import ttk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from datetime import datetime, timedelta

def initialize_home_tab(notebook, user_data=None):
    
    # Create home tab
    home_frame = ttk.Frame(notebook)
    notebook.add(home_frame, text="Home")
    
    # Create main layout with two columns
    left_frame = ttk.Frame(home_frame, padding=10)
    left_frame.grid(row=0, column=0, sticky="nsew")
    
    right_frame = ttk.Frame(home_frame, padding=10)
    right_frame.grid(row=0, column=1, sticky="nsew")
    
    home_frame.columnconfigure(0, weight=1)
    home_frame.columnconfigure(1, weight=1)
    
    # Get user_id and name from user_data or use default values
    user_id = None
    user_name = "Guest"
    
    # Connect to the database - moved connection establishment closer to where it's used
    conn = sqlite3.connect('data/quizlytics.db')
    cursor = conn.cursor()
    
    if user_data:
        if isinstance(user_data, dict) and 'id' in user_data:
            user_id = user_data['id']
            user_name = user_data.get('name', 'User')
        elif isinstance(user_data, tuple) and len(user_data) > 0:
            user_id = user_data[0]  # Assuming first element is id
            user_name = user_data[1] if len(user_data) > 1 else 'User'  # Assuming second element is name
        elif hasattr(user_data, 'id'):
            user_id = user_data.id
            user_name = getattr(user_data, 'name', 'User')
    
    # If still no user_id, try to get the most recent user
    if not user_id:
        cursor.execute("SELECT id,name FROM users ORDER BY signup_date DESC LIMIT 1")
        result = cursor.fetchone()
        if result:
            user_id,user_name = result
        else:
            # Create a placeholder message if no users exist
            ttk.Label(home_frame, text="Welcome to Quizlytics!", font=("Helvetica", 16, "bold")).pack(pady=20)
            ttk.Label(home_frame, text="Please log in or create an account to view your statistics.", font=("Helvetica", 12)).pack(pady=10)
            conn.close()  # Close connection before returning
            return home_frame
    
    # ===== LEFT COLUMN: User Stats =====
    # Removed redundant database connection that was here
    
    # Header
    ttk.Label(left_frame, text=f"Dive into the World of Quizzes!", font=("Helvetica", 16, "bold")).pack(pady=10)
    
    # Stats container
    stats_frame = ttk.Frame(left_frame, padding=10)
    stats_frame.pack(fill="x", pady=10)
    
    # Box styling
    style = ttk.Style()
    style.configure("Stats.TFrame", background="#f0f0ff", borderwidth=2, relief="ridge")
    
    # 1. TOTAL QUIZZES ATTEMPTED
    quiz_frame = ttk.Frame(stats_frame, style="Stats.TFrame", padding=15)
    quiz_frame.pack(fill="x", pady=5)
    
    # Get quiz count - using fresh connection with immediate commit mode
    conn.isolation_level = None  # This enables autocommit mode
    cursor.execute("SELECT COUNT(*) FROM quiz_results WHERE user_id = ?", (user_id,))
    quiz_count = cursor.fetchone()[0]
    
    ttk.Label(quiz_frame, text="Total Quizzes Attempted", font=("Helvetica", 12, "bold")).pack()
    ttk.Label(quiz_frame, text=str(quiz_count), font=("Helvetica", 24), foreground="#3366cc").pack()
    
    # 2. AVERAGE SCORE
    score_frame = ttk.Frame(stats_frame, style="Stats.TFrame", padding=15)
    score_frame.pack(fill="x", pady=5)
    
    # Calculate average score - using PRAGMA to ensure no caching
    cursor.execute("PRAGMA query_only = OFF")  # Disable query-only mode to ensure fresh data
    cursor.execute("""
        SELECT AVG(correct_answers * 100.0 / total_questions) 
        FROM quiz_results 
        WHERE user_id = ?
    """, (user_id,))
    avg_score = cursor.fetchone()[0]
    
    if avg_score is None:
        avg_score = 0
    
    ttk.Label(score_frame, text="Average Score", font=("Helvetica", 12, "bold")).pack()
    ttk.Label(score_frame, text=f"{avg_score:.1f}%", font=("Helvetica", 24), foreground="#33aa33").pack()
    
    #  DAILY STREAK
    streak_frame = ttk.Frame(stats_frame, style="Stats.TFrame", padding=15)
    streak_frame.pack(fill="x", pady=5)
    
    # Calculate current streak - ensure we're getting fresh data
    cursor.execute("BEGIN IMMEDIATE")  # This will fail if the database is locked, ensuring we get the latest data
    cursor.execute("""
        SELECT date_taken FROM quiz_results 
        WHERE user_id = ? 
        ORDER BY date_taken DESC
    """, (user_id,))
    
    dates = [datetime.strptime(row[0], '%Y-%m-%d %H:%M:%S') for row in cursor.fetchall()]
    cursor.execute("COMMIT")  # End the transaction
    
    current_streak = 0
    if dates:
        # Get today's date and yesterday's date
        today = datetime.now().date()
        yesterday = today - timedelta(days=1)
        
        # Check if quiz taken today
        today_quiz = any(date.date() == today for date in dates)
        yesterday_quiz = any(date.date() == yesterday for date in dates)
        
        # Start counting streak
        if today_quiz:
            current_streak = 1
            check_date = yesterday
            date_index = 1
            
            while date_index < len(dates):
                if any(date.date() == check_date for date in dates):
                    current_streak += 1
                    check_date = check_date - timedelta(days=1)
                else:
                    break
        elif yesterday_quiz:
            current_streak = 1
            check_date = yesterday - timedelta(days=1)
            date_index = 1
            
            while date_index < len(dates):
                if any(date.date() == check_date for date in dates):
                    current_streak += 1
                    check_date = check_date - timedelta(days=1)
                else:
                    break
    
    ttk.Label(streak_frame, text="Daily Streak", font=("Helvetica", 12, "bold")).pack()
    ttk.Label(streak_frame, text=str(current_streak), font=("Helvetica", 24), foreground="#cc3366").pack()
    ttk.Label(streak_frame, text="days", font=("Helvetica", 10)).pack()
    
    # 5. ACHIEVEMENTS
    achievement_frame = ttk.Frame(right_frame, padding=10)
    achievement_frame.pack(fill="x", pady=10)
    
    ttk.Label(achievement_frame, text="Achievements", font=("Helvetica", 14, "bold")).pack(anchor="w")
    
    # Calculate achievements
    achievements = []
    
    # Achievement 1: Quiz Count Milestones
    if quiz_count >= 1:
        achievements.append(("Quiz Taker", "Complete your first quiz", True))
    else:
        achievements.append(("Quiz Taker", "Complete your first quiz", False))
    
    if quiz_count >= 5:
        achievements.append(("Quiz Enthusiast", "Complete 5 quizzes", True))
    else:
        achievements.append(("Quiz Enthusiast", "Complete 5 quizzes", False))
    
    if quiz_count >= 10:
        achievements.append(("Quiz Master", "Complete 10 quizzes", True))
    else:
        achievements.append(("Quiz Master", "Complete 10 quizzes", False))
    
    # Achievement 2: High Score
    cursor.execute("""
        SELECT MAX(correct_answers * 100.0 / total_questions) 
        FROM quiz_results 
        WHERE user_id = ?
    """, (user_id,))
    max_score = cursor.fetchone()[0] or 0
    
    if max_score >= 90:
        achievements.append(("Scholar", "Score 90% or higher on a quiz", True))
    else:
        achievements.append(("Scholar", "Score 90% or higher on a quiz", False))
    
    if max_score == 100 and quiz_count > 0:
        achievements.append(("Perfectionist", "Score 100% on a quiz", True))
    else:
        achievements.append(("Perfectionist", "Score 100% on a quiz", False))
    
    # Achievement 3: Streak achievements
    if current_streak >= 3:
        achievements.append(("Consistent Learner", "3-day quiz streak", True))
    else:
        achievements.append(("Consistent Learner", "3-day quiz streak", False))
    
    if current_streak >= 7:
        achievements.append(("Weekly Wizard", "7-day quiz streak", True))
    else:
        achievements.append(("Weekly Wizard", "7-day quiz streak", False))
    
    # Display achievements
    achievement_list = ttk.Frame(achievement_frame)
    achievement_list.pack(fill="x", pady=5)
    
    for i, (title, description, earned) in enumerate(achievements):
        achievement_row = ttk.Frame(achievement_list)
        achievement_row.pack(fill="x", pady=2)
        
        # Use a checkmark for earned achievements, empty circle for unearned
        if earned:
            status_text = "✅"
            status_color = "#339933"
        else:
            status_text = "○"
            status_color = "#999999"
        
        ttk.Label(achievement_row, text=status_text, font=("Helvetica", 12), foreground=status_color).pack(side="left", padx=5)
        
        achievement_text = ttk.Frame(achievement_row)
        achievement_text.pack(side="left", fill="x", expand=True)
        
        ttk.Label(achievement_text, text=title, font=("Helvetica", 10, "bold")).pack(anchor="w")
        ttk.Label(achievement_text, text=description, font=("Helvetica", 9)).pack(anchor="w")
    
    # Close connection when done
    conn.close()
    
    # Add a refresh button to manually update the stats if needed
    refresh_button = tk.Button(
        left_frame,
        text="Refresh Stats",
        command=lambda: refresh_home_tab(notebook, user_data),bg="#9c6ade",fg="#f5f7fa",font=("Arial", 10, "bold"),padx=10, pady=5
    )
    refresh_button.pack(pady=10)
    
    return home_frame

def refresh_home_tab(notebook, user_data):    
    home_index = None  # Store the index of the Home tab
    
    #Find and remove the current Home tab
    for tab_id in range(notebook.index("end")):
        if notebook.tab(tab_id, "text") == "Home":
            home_index = tab_id  # Store its index
            notebook.forget(tab_id)
            break  
    
    #Reinitialize the Home tab
    new_home_tab = initialize_home_tab(notebook, user_data)  # Create a new tab
    
    #Insert the new Home tab at the original position
    if home_index is not None:
        notebook.insert(home_index, new_home_tab, text="Home")
    
    #Select the Home tab to make it visible
    notebook.select(home_index)
