app_name = "face_recognition_attendance"
app_title = "Face Recognition Attendance"
app_publisher = "Your Company"
app_description = "Face Recognition based Attendance System for ERPNext"
app_icon = "octicon octicon-person"
app_color = "blue"
app_email = "support@yourcompany.com"
app_license = "MIT"

# Document Events
doc_events = {
    "Employee": {
        # This function (validate_employee_face) is not defined in the PDF's
        # attendance_api.py, but is mentioned in the hooks.
        # You may need to add it or remove this line.
        "validate": "face_recognition_attendance.api.attendance_api.validate_employee_face"
    }
}

# Scheduled Tasks
scheduler_events = {
    "daily": [
        # This function (cleanup_old_face_logs) is not defined in the PDF's
        # attendance_api.py, but is a good practice to implement.
        "face_recognition_attendance.api.attendance_api.cleanup_old_face_logs"
    ]
}

# Web pages
website_route_rules = [
    {"from_route": "/face-attendance", "to_route": "face-attendance/index"}
]

# Permissions
permission_query_conditions = {
    # This function (get_permission_query_conditions) is not defined in the
    # PDF's attendance_api.py, but is mentioned here.
    "Face Attendance Log": "face_recognition_attendance.api.attendance_api.get_permission_query_conditions"
}

