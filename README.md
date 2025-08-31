# 🧠 Quizlytics - Interactive Quiz Application

[![Python](https://img.shields.io/badge/Python-3.7+-blue.svg)](https://www.python.org/downloads/)

A modern, feature-rich quiz application built with Python and Tkinter that helps users test their knowledge across multiple subjects and difficulty levels. Quizlytics provides an engaging learning experience with comprehensive analytics and performance tracking.

## ✨ Features

### 🎯 **Core Functionality**
- **Multi-Subject Quizzes**: Mathematics, Science, History, Geography, and Literature
- **Adaptive Difficulty**: Easy, Medium, and Hard levels for progressive learning
- **User Authentication**: Secure signup/login system with password hashing
- **Real-time Scoring**: Instant feedback and performance tracking

### 📊 **Analytics & Insights**
- **Performance Dashboard**: Visual representation of quiz statistics
- **Progress Tracking**: Monitor improvement over time
- **Subject-wise Analysis**: Detailed breakdown by subject and difficulty
- **Score History**: Track all quiz attempts with timestamps
- **Export Reports**: Download detailed performance reports in text format

### 🎨 **User Experience**
- **Modern UI**: Clean, intuitive interface with a professional color scheme
- **Responsive Design**: Adapts to different screen sizes
- **Interactive Elements**: Engaging quiz interface with smooth transitions
- **Personalized Dashboard**: Customized view based on user performance

### 🔒 **Security Features**
- **Password Hashing**: SHA-256 encryption for user passwords
- **Input Validation**: Comprehensive form validation and sanitization
- **SQL Injection Protection**: Parameterized queries for database security

## 🚀 Installation

### Prerequisites
- Python 3.7 or higher
- pip (Python package installer)

### Step-by-Step Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/quizlytics.git
   cd quizlytics
   ```

2. **Install required dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**
   ```bash
   python auth.py
   ```

## 📋 Requirements

Create a `requirements.txt` file with the following dependencies:

```txt
tkinter
matplotlib
numpy
sqlite3
```

*Note: `tkinter` and `sqlite3` are included with Python by default on most installations.*

## 🎮 Usage Guide

### Getting Started
1. **Launch the Application**: Run `python auth.py`
2. **Create Account**: Click "Sign Up" to create a new account
3. **Login**: Use your credentials to access the dashboard
4. **Start Quizzing**: Choose a subject and difficulty level to begin

### Dashboard Features
- **Home Tab**: Overview of your quiz statistics and recent performance
- **Analysis Tab**: Detailed performance analytics with charts and graphs
- **Settings Tab**: Export your quiz reports and manage preferences

### Quiz Experience
- **Question Format**: Multiple choice questions with 4 options
- **Timer**: Track time taken for each quiz
- **Instant Feedback**: See correct answers immediately after submission
- **Score Calculation**: Percentage-based scoring system


## 🗄️ Database Schema

### Users Table
- `id`: Unique user identifier
- `name`: User's full name
- `email`: Unique email address
- `password`: Hashed password
- `signup_date`: Account creation date

### Questions Table
- `id`: Unique question identifier
- `subject`: Subject category
- `difficulty`: Difficulty level
- `question`: Question text
- `option_a/b/c/d`: Multiple choice options
- `correct_answer`: Correct option

### Quiz Results Table
- `id`: Unique result identifier
- `user_id`: Reference to user
- `subject`: Quiz subject
- `difficulty`: Quiz difficulty
- `correct_answers`: Number of correct answers
- `total_questions`: Total questions in quiz
- `time_taken`: Time taken (seconds)
- `date_taken`: Quiz completion timestamp


## 🔧 Customization

### Adding New Questions
Edit the `auth.py` file and add questions to the `sample_questions` list:

```python
sample_questions = [
    ('Subject', 'Difficulty', 'Question text?', 'Option A', 'Option B', 'Option C', 'Option D', 'Correct Answer'),
    # Add more questions here
]
```

### Modifying Subjects
Update the subject list in the database initialization section of `auth.py`.

### UI Customization
Modify the `colors` dictionary in each module to change the application's appearance.


