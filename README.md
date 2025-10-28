# Face_Recognition_System

A comprehensive Face Recognition based Attendance System for ERPNext/Frappe.

## Overview

This project is a complete Frappe app that integrates face recognition technology with ERPNext's attendance system. It allows employees to mark their attendance using facial recognition, eliminating the need for manual check-in/check-out processes.

## Features

- **Face Registration**: Register employee faces for attendance tracking
- **Real-time Recognition**: Use camera to recognize and mark attendance
- **Automatic Attendance Creation**: Automatically creates attendance records in ERPNext
- **Duplicate Prevention**: Prevents multiple check-ins within specified time intervals
- **Comprehensive Logging**: Maintains detailed logs of all attendance attempts
- **Confidence Scoring**: Configurable confidence threshold for face matching

## Project Structure

```
face_recognition_attendance/
├── api/                          # API endpoints
├── doctype/                      # ERPNext DocTypes
│   ├── employee_face_encoding/  # Employee face data
│   ├── face_attendance_log/     # Attendance logs
│   └── face_attendance_settings/ # System settings
├── public/                       # Static assets
└── www/                         # Web pages
```

## Installation

See the detailed installation instructions in the `face_recognition_attendance/README.md` file.

## Requirements

- ERPNext 13.x or higher
- Python 3.6+
- Camera access
- Dlib library

## License

MIT

