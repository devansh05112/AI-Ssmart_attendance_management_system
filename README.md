# 🎓 AI-Based Attendance Management System Using Face Recognition

An AI-powered Attendance Management System built with **Python**, **Flask**, **OpenCV**, and the **face_recognition** library. The system automatically marks student attendance using facial recognition, provides an interactive dashboard, generates reports, and supports exporting data in multiple formats.

---

## 📖 Overview

Traditional attendance systems are time-consuming and vulnerable to proxy attendance. This project automates the attendance process using facial recognition technology, providing a secure, fast, and accurate solution for educational institutions.

The application includes student management, face registration, automatic attendance marking, analytics, and report generation through a user-friendly web interface.

---

## ✨ Features

### 👨‍💼 Admin Features

- Secure Admin Login
- Dashboard with Analytics
- Student Registration
- Student Management (Edit/Delete)
- Student Profile
- Face Registration
- Automatic Attendance
- Attendance History
- Search Students
- Reports Dashboard
- Attendance Statistics
- Monthly Attendance Charts
- Department-wise Analytics
- Export Reports (PDF)
- Export Reports (Excel)
- Export Reports (CSV)
- Email Attendance Reports

---

## 🤖 AI Features

- Face Detection
- Face Encoding
- Face Recognition
- Automatic Attendance Marking
- Duplicate Attendance Prevention
- Real-Time Recognition

---

## 🛠️ Tech Stack

### Backend

- Python 3.11
- Flask

### AI & Computer Vision

- OpenCV
- face_recognition
- NumPy

### Database

- SQLite3

### Frontend

- HTML5
- CSS3
- JavaScript
- Jinja2

### Reporting

- ReportLab
- Pandas
- OpenPyXL
- CSV Module
- SMTP (Email Reports)

### Visualization

- Chart.js

---

# 📁 Project Structure

```text
attendance_project/
│
├── app.py
├── config.py
├── requirements.txt
├── attendance.db
│
├── database/
│
├── templates/
│   ├── login.html
│   ├── dashboard.html
│   ├── students.html
│   ├── register_student.html
│   ├── edit_student.html
│   ├── attendance.html
│   ├── reports.html
│   └── student_profile.html
│
├── static/
│   ├── css/
│   ├── faces/
│   └── encodings/
│
├── uploads/
├── exports/
│
└── utils/
    ├── face_capture.py
    ├── face_encoding.py
    ├── face_recognition_engine.py
    └── camera.py
```

---

# ⚙️ Installation

## 1. Clone Repository

```bash
git clone https://github.com/yourusername/attendance-management-system.git
```

---

## 2. Navigate to Project

```bash
cd attendance-management-system
```

---

## 3. Create Virtual Environment

Windows

```bash
python -m venv .venv
```

Activate

```bash
.venv\Scripts\activate
```

---

## 4. Install Dependencies

```bash
pip install -r requirements.txt
```

---

## 5. Run Application

```bash
python app.py
```

---

Open

```
http://127.0.0.1:5000
```

---

# 📸 Attendance Workflow

```
Admin Login
      │
      ▼
Register Student
      │
      ▼
Capture Face
      │
      ▼
Generate Face Encoding
      │
      ▼
Store Encoding (.pkl)
      │
      ▼
Start Attendance
      │
      ▼
Detect Face
      │
      ▼
Recognize Student
      │
      ▼
Mark Attendance
      │
      ▼
Generate Reports
```

---

# 📊 Modules

- Admin Login
- Dashboard
- Student Registration
- Student Management
- Face Registration
- Automatic Attendance
- Reports
- PDF Export
- Excel Export
- CSV Export
- Email Reports
- Attendance Analytics

---

# 📦 Python Libraries Used

```text
Flask
OpenCV
face_recognition
NumPy
SQLite3
Pandas
OpenPyXL
ReportLab
pickle
csv
datetime
os
smtplib
EmailMessage
threading
```

---

# 🗄️ Database Tables

### Students

- id
- roll_no
- name
- course
- year
- department
- email
- phone

### Attendance

- id
- student_id
- date
- time
- status

### Admin

- id
- username-> admin
- password-> admin123

---

# 📈 Reports

The system can generate:

- PDF Reports
- Excel Reports
- CSV Reports
- Email Reports
- Attendance Percentage
- Monthly Attendance
- Department Statistics

---

# 🚀 Future Improvements

- Cloud Database (MySQL/PostgreSQL)
- Mobile Application
- Multi-Camera Support
- Parent Notification System
- QR Attendance
- Cloud Backup
- Multi-Admin Login
- Face Mask Recognition
- Student Portal
- AI Attendance Prediction


```
screenshots/
├── login.png
├── dashboard.png
├── students.png
├── attendance.png
└── reports.png
```

---

# 🎯 Learning Outcomes

Through this project, the following concepts were implemented:

- Flask Web Development
- SQLite Database
- OpenCV
- Face Recognition
- Computer Vision
- Authentication
- Session Management
- CRUD Operations
- Report Generation
- Email Automation
- Dashboard Analytics
- AI Integration

---

# 👨‍💻 Author

**Devansh Tiwari**

B.Tech Artificial Intelligence & Machine Learning

---

# 📄 License

This project is developed for educational purposes as a major academic project.

---

# ⭐ Acknowledgement

Special thanks to the open-source community and the developers of Python, Flask, OpenCV, and the face_recognition library for providing powerful tools that made this project possible.