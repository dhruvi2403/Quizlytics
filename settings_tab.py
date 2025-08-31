import sqlite3
import tkinter as tk
from tkinter import filedialog, messagebox

def initialize_settings_tab(notebook, user_data):
    """Initialize the Settings tab with a download report button."""
    settings_tab = tk.Frame(notebook, bg="#F5F5F5")  # Light background
    notebook.add(settings_tab, text="Settings")  # Add to notebook

    if user_data:
        if isinstance(user_data, dict) and 'id' in user_data:
            user_id = user_data['id']
        elif isinstance(user_data, tuple) and len(user_data) > 0:
            user_id = user_data[0]  # Assuming first element is id
        elif hasattr(user_data, 'id'):
            user_id = user_data.id

    # "Download Report" button
    download_button = tk.Button(
        settings_tab,
        text="Download Report",
        command=lambda: export_quiz_report(user_id),  # Pass user_name
        font=("Arial", 12),
        bg="#4CAF50", fg="white",
        padx=10, pady=5
    )
    download_button.pack(pady=20)

    return settings_tab

def export_quiz_report(user_id, db_path="data/quizlytics.db"):    
    try:
        # Connect to the database
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        # Fetch quiz results for the user
        cursor.execute("""
            SELECT subject, difficulty, correct_answers, total_questions, time_taken, date_taken
            FROM quiz_results
            WHERE user_id = ?
            ORDER BY date_taken DESC
        """, (user_id,))
        
        results = cursor.fetchall()
        conn.close()

        # Check if there are results
        if not results:
            messagebox.showinfo("No Data", "No quiz attempts found for this user.")
            return

        # Define column widths (slightly increased for better spacing)
        col_widths = [15, 12, 9, 8, 10, 20]  # Adjust width for each column

        # Header Formatting
        file_content = f"""
{"="*70}
                    QUIZ PERFORMANCE REPORT
{"="*70}

Total Quizzes Attempted: {len(results)}

{"-"*70}
| { "Subject".ljust(col_widths[0]) } | { "Difficulty".ljust(col_widths[1]) } | { "Correct".rjust(col_widths[2]) } | { "Total".rjust(col_widths[3]) } | { "Time (s)".rjust(col_widths[4]) } | { "Date Taken".ljust(col_widths[5]) } |
{"-"*70}
"""

        for row in results:
            subject, difficulty, correct, total, time_taken, date_taken = row
            file_content += f"| {subject.ljust(col_widths[0])} | {difficulty.ljust(col_widths[1])} | {str(correct).rjust(col_widths[2])} | {str(total).rjust(col_widths[3])} | {str(time_taken).rjust(col_widths[4])} | {date_taken.ljust(col_widths[5])} |\n"

        file_content += "-"*70 + "\n"

        # Ask the user where to save the file
        root = tk.Tk()
        root.withdraw()  # Hide the main Tkinter window
        file_path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text Files", "*.txt")],
            title="Save Quiz Results",
            initialfile=f"quiz_results.txt"  
        )

        # If user cancels, do nothing
        if not file_path:
            return

        # Write data to the file
        with open(file_path, "w", encoding="utf-8") as file:
            file.write(file_content)

        messagebox.showinfo("Success", f"Quiz results saved successfully!\nFile: {file_path}")

    except Exception as e:
        messagebox.showerror("Error", f"An error occurred: {e}")
