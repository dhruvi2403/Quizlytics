import tkinter as tk
from tkinter import ttk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import sqlite3
import numpy as np
import os

def initialize_analysis_tab(notebook, user_data):
    # Create the analysis tab
    analysis_tab = tk.Frame(notebook, bg="#f5f5f5")
    notebook.add(analysis_tab, text="Analysis")
    
    # Get the user ID
    # user_id = user_data.get("user_id")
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
    
    # Create header with title and refresh button
    header_frame = tk.Frame(analysis_tab, bg="#f5f5f5")
    header_frame.pack(fill=tk.X, padx=20, pady=10)
    
    title_label = tk.Label(
        header_frame, 
        text="Performance Analysis", 
        font=("Arial", 16, "bold"), 
        bg="#f5f5f5",
        fg="#333333"
    )
    title_label.pack(side=tk.LEFT)
    
    # Add refresh button
    refresh_button = tk.Button(
        header_frame,
        text="Refresh",
        font=("Arial", 10),
        bg="#4CAF50",
        fg="white",
        padx=10,
        command=lambda: refresh_analysis(analysis_content_frame, user_id)
    )
    refresh_button.pack(side=tk.RIGHT)
    
    # Create scrollable content frame
    canvas = tk.Canvas(analysis_tab, bg="#f5f5f5")
    scrollbar = ttk.Scrollbar(analysis_tab, orient="vertical", command=canvas.yview)
    
    analysis_content_frame = tk.Frame(canvas, bg="#f5f5f5")
    analysis_content_frame.bind(
        "<Configure>",
        lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
    )
    
    canvas.create_window((0, 0), window=analysis_content_frame, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)
    
    canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)
    scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    # Initialize the analysis with data
    initialize_analysis_content(analysis_content_frame, user_id)
    
    return analysis_tab

def refresh_analysis(parent_frame, user_id):
    # Clear existing widgets
    for widget in parent_frame.winfo_children():
        widget.destroy()
    
    # Reinitialize the content
    initialize_analysis_content(parent_frame, user_id)

def get_db_connection():
    # Handle different possible working directories
    db_paths = [
        "data/quizlytics.db",            # Direct path
        os.path.join("data", "quizlytics.db"),  # OS path join
        "../data/quizlytics.db",         # One directory up
        "quizlytics.db"                  # Fallback to root directory
    ]
    
    # Try each path until one works
    for db_path in db_paths:
        if os.path.exists(db_path):
            return sqlite3.connect(db_path)
    
    # If none found, try the main path anyway
    return sqlite3.connect("data/quizlytics.db")

def initialize_analysis_content(parent_frame, user_id):
    # Connect to database
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Debug message - add a temporary label showing user ID
        debug_frame = tk.Frame(parent_frame, bg="#f5f5f5")
        debug_frame.pack(fill=tk.X, pady=5)
        
        # Check if user has taken any quizzes - updated query
        cursor.execute("""
            SELECT COUNT(*) FROM quiz_results WHERE user_id = ?
        """, (user_id,))
        
        quiz_count = cursor.fetchone()[0]
        
        # Add debug info about query results
        tk.Label(
            debug_frame,
            text=f"User ID: {user_id} | Found {quiz_count} quizzes",
            font=("Arial", 10),
            bg="#f5f5f5",
            fg="#555555"
        ).pack(side=tk.LEFT)
        
        if quiz_count == 0:
            # Show message if no quizzes taken yet
            tk.Label(
                parent_frame,
                text="You haven't taken any quizzes yet.\nComplete quizzes to see your performance analysis.",
                font=("Arial", 12),
                bg="#f5f5f5",
                fg="#555555",
                justify="center"
            ).pack(pady=50)
            conn.close()
            return
        
        # Create the visualization sections
        create_performance_over_time(parent_frame, user_id, conn, cursor)
        create_accuracy_by_category(parent_frame, user_id, conn, cursor)
        create_time_vs_score(parent_frame, user_id, conn, cursor)
        
        conn.close()
        
    except Exception as e:
        # Show error message if something goes wrong
        error_frame = tk.Frame(parent_frame, bg="#f5f5f5")
        error_frame.pack(fill=tk.X, pady=20)
        
        tk.Label(
            error_frame,
            text=f"Error loading analysis: {str(e)}",
            font=("Arial", 12),
            bg="#f5f5f5",
            fg="red",
            justify="center"
        ).pack(pady=10)

def create_performance_over_time(parent_frame, user_id, conn, cursor):
    # """Create line chart showing quiz scores over time"""
    section_frame = create_section_frame(parent_frame, "Quiz Attempts by Subject")
    
    cursor.execute("""
        SELECT subject, COUNT(*) as count
        FROM quiz_results 
        WHERE user_id = ?
        GROUP BY subject
    """, (user_id,))
    
    subject_data = cursor.fetchall()
    
    if subject_data:
        fig, ax = plt.figure(figsize=(4, 3), dpi=100), plt.subplot(111)
        
        subjects = [row[0] for row in subject_data]
        counts = [row[1] for row in subject_data]
        
        # Use pie chart for subject distribution
        ax.pie(counts, labels=subjects, autopct='%1.1f%%',
                startangle=90, shadow=False,
                colors=['#ff9999','#66b3ff','#99ff99','#ffcc99','#c2c2f0'])
        
        ax.set_title('Quiz Subjects')
        plt.tight_layout()
        
        canvas = FigureCanvasTkAgg(fig, master=section_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        return fig
    
    return None

def create_accuracy_by_category(parent_frame, user_id, conn, cursor):
    # Create bar graph showing performance in different subjects
    section_frame = create_section_frame(parent_frame, "Accuracy by Category")
    
    # Get subject accuracy data - updated query
    cursor.execute("""
        SELECT subject, AVG(correct_answers * 100.0 / total_questions) as avg_score 
        FROM quiz_results 
        WHERE user_id = ? 
        GROUP BY subject
    """, (user_id,))
    
    subject_data = cursor.fetchall()
    
    if not subject_data:
        tk.Label(
            section_frame,
            text="No subject data available",
            font=("Arial", 10),
            bg="#f5f5f5",
            fg="#555555"
        ).pack(pady=20)
        return
    
    # Process the data for plotting
    subjects = [row[0] for row in subject_data]
    avg_scores = [row[1] for row in subject_data]
    
    # Create the figure
    fig, ax = plt.subplots(figsize=(8, 4), dpi=100)
    
    # Plot the bar chart
    bars = ax.bar(subjects, avg_scores, color="#3F51B5")
    
    # Add data labels on top of each bar
    for bar in bars:
        height = bar.get_height()
        ax.text(
            bar.get_x() + bar.get_width()/2.,
            height + 1,
            f'{height:.1f}%',
            ha='center',
            va='bottom',
            fontsize=9
        )
    
    # Set title and labels
    ax.set_title('Average Score by Subject')
    ax.set_xlabel('Subject')
    ax.set_ylabel('Average Score (%)')
    
    # Set y-axis to go from 0 to 100 for percentage
    ax.set_ylim(0, 100)
    
    # Rotate x-axis labels if there are many subjects
    if len(subjects) > 4:
        plt.xticks(rotation=45)
    
    # Add grid for better readability
    ax.grid(True, linestyle='--', alpha=0.7, axis='y')
    
    plt.tight_layout()
    
    # Embed the plot in the tkinter frame
    canvas = FigureCanvasTkAgg(fig, master=section_frame)
    canvas.draw()
    canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

def create_time_vs_score(parent_frame, user_id, conn, cursor):
    # """Create scatter plot showing time taken vs. score"""
    section_frame = create_section_frame(parent_frame, "Time Taken vs. Score")
    
    # Get quiz times and scores - updated query
    cursor.execute("""
        SELECT time_taken, (correct_answers * 100.0 / total_questions) as score_percentage, subject 
        FROM quiz_results 
        WHERE user_id = ?
    """, (user_id,))
    
    time_score_data = cursor.fetchall()
    
    if not time_score_data:
        tk.Label(
            section_frame,
            text="No time vs. score data available",
            font=("Arial", 10),
            bg="#f5f5f5",
            fg="#555555"
        ).pack(pady=20)
        return
    
    times = [row[0] for row in time_score_data]  # time in seconds
    scores = [row[1] for row in time_score_data]  # score in percentage
    subjects = [row[2] for row in time_score_data]  # subject names
    
    # Get unique subjects for coloring
    unique_subjects = list(set(subjects))
    colors = plt.cm.tab10(np.linspace(0, 1, len(unique_subjects)))
    
    # Create a color map for subject to color
    subject_color_map = {subject: colors[i] for i, subject in enumerate(unique_subjects)}
    
    # Convert times to minutes for better readability
    times_minutes = [t/60 for t in times]
    
    # Create the figure
    fig, ax = plt.subplots(figsize=(8, 4), dpi=100)
    
    # Plot scatter points with different colors by subject
    for subject in unique_subjects:
        indices = [i for i, s in enumerate(subjects) if s == subject]
        ax.scatter(
            [times_minutes[i] for i in indices],
            [scores[i] for i in indices],
            label=subject,
            alpha=0.7
        )
    
    # Add trend line
    if len(times_minutes) > 1:
        z = np.polyfit(times_minutes, scores, 1)
        p = np.poly1d(z)
        ax.plot(
            sorted(times_minutes),
            p(sorted(times_minutes)),
            "r--",
            alpha=0.7,
            label="Trend"
        )
    
    # Set title and labels
    ax.set_title('Time Taken vs. Score')
    ax.set_xlabel('Time Taken (minutes)')
    ax.set_ylabel('Score (%)')
    
    # Set y-axis to go from 0 to 100 for percentage
    ax.set_ylim(0, 100)
    
    # Add grid for better readability
    ax.grid(True, linestyle='--', alpha=0.7)
    
    # Add legend for subjects
    ax.legend(title="Subjects")
    
    plt.tight_layout()
    
    # Embed the plot in the tkinter frame
    canvas = FigureCanvasTkAgg(fig, master=section_frame)
    canvas.draw()
    canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

def create_section_frame(parent_frame, title):
    """Create a framed section with title for a visualization"""
    section_frame = tk.Frame(
        parent_frame,
        bg="white",
        highlightbackground="#dddddd",
        highlightthickness=1,
        padx=10,
        pady=10
    )
    section_frame.pack(fill=tk.X, expand=True, padx=20, pady=10)
    
    # Add section title
    tk.Label(
        section_frame,
        text=title,
        font=("Arial", 12, "bold"),
        bg="white",
        fg="#333333",
        anchor="w"
    ).pack(fill=tk.X, pady=(0, 10))
    
    return section_frame