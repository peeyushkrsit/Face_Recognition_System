# Face Recognition Attendance

A comprehensive Face Recognition based Attendance System for ERPNext/Frappe.

## Features

- Face registration for employees
- Real-time face recognition for attendance
- Automatic attendance log creation
- Integration with ERPNext Attendance module
- Camera-based face capture
- Confidence scoring system
- Duplicate check-in prevention
- Comprehensive logging and audit trail

## Installation

1. From your frappe-bench directory, create the new app:
   ```bash
   bench new-app face_recognition_attendance
   ```

2. Install the app on your site:
   ```bash
   bench --site [your.site.name] install-app face_recognition_attendance
   ```

3. Install the required python packages:
   ```bash
   bench pip install face-recognition opencv-python numpy pillow
   ```

4. Run database migrations:
   ```bash
   bench --site [your.site.name] migrate
   ```

5. Build the JS/CSS assets:
   ```bash
   bench build --app face_recognition_attendance
   ```

6. Restart the bench:
   ```bash
   bench restart
   ```

## Setup

1. Go to "Face Attendance Settings" and enable the system
2. Configure the confidence threshold and other settings
3. Register employee faces in "Employee Face Encoding"
4. Access the face attendance page at `/face-attendance`

## Usage

### Registering Employee Faces

1. Go to "Employee Face Encoding" DocType
2. Create a new document for an employee
3. Upload a face image or use the "Capture from Camera" button
4. The face encoding will be automatically generated

### Marking Attendance

1. Navigate to `/face-attendance` page
2. Ensure you have granted camera permissions
3. Select "Check In" or "Check Out"
4. Click the capture button
5. Attendance will be automatically logged if face is recognized

## Requirements

- ERPNext 13.x or higher
- Python 3.6+
- Camera access for face capture
- Dlib library (required by face-recognition)

## Support

For issues and questions, please contact support@yourcompany.com

## License

MIT

