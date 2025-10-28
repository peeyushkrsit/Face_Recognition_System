import frappe
from frappe import _
import face_recognition
import numpy as np
import json
import base64
from PIL import Image
import io
from datetime import datetime, timedelta

#
# HELPER FUNCTIONS
#

def validate_employee_face(doc, method):
    """Placeholder for employee validation"""
    pass

def cleanup_old_face_logs():
    """Placeholder for cleanup task"""
    pass

def get_permission_query_conditions(user):
    """Placeholder for permission query"""
    return ""

def save_face_image(image_bytes, employee_id, prefix="face_cap"):
    """Saves captured image as a File doc and returns it"""
    try:
        file_name = f"{prefix}_{employee_id}_{frappe.utils.now_datetime().strftime('%Y-%m-%d_%H-%M-%S')}.jpg"
        file_doc = frappe.get_doc({
            "doctype": "File",
            "file_name": file_name,
            "attached_to_doctype": "Employee",
            "attached_to_name": employee_id,
            "content": image_bytes,
            "is_private": 0, # Public so it can be viewed in logs
        })
        file_doc.save(ignore_permissions=True)
        return file_doc
    except Exception as e:
        frappe.log_error(f"Failed to save face image: {str(e)}")
        return None

#
# MAIN ATTENDANCE CAPTURE API
#

@frappe.whitelist(allow_guest=False) # Set allow_guest=True for Kiosk mode
def capture_attendance(image_data, log_type="IN", device_id=None):
    """
    Main API endpoint for face recognition attendance
    Args:
        image_data: Base64 encoded image
        log_type: "IN" or "OUT"
        device_id: Optional device identifier
    Returns:
        dict: Recognition result with employee details
    """
    try:
        # Check if face attendance is enabled
        settings = frappe.get_single("Face Attendance Settings")
        if not settings.enable_face_attendance:
            return {"success": False, "message": "Face attendance is currently disabled"}

        # Decode image
        image_bytes = base64.b64decode(image_data.split(',')[1] if ',' in image_data else image_data)
        image = Image.open(io.BytesIO(image_bytes))
        image_array = np.array(image)

        # Detect faces in the captured image
        face_locations = face_recognition.face_locations(image_array)

        if not face_locations:
            return {"success": False, "message": "No face detected. Please position your face clearly."}

        if len(face_locations) > 1:
            return {"success": False, "message": "Multiple faces detected. Please ensure only one person is in frame."}

        # Generate encoding for captured face
        captured_encodings = face_recognition.face_encodings(image_array, face_locations)

        if not captured_encodings:
            return {"success": False, "message": "Could not process face. Please try again."}

        captured_encoding = captured_encodings[0]

        # Get all active employee encodings
        employee_encodings = frappe.get_all(
            "Employee Face Encoding",
            filters={"is_active": 1, "face_encoding": ["is", "set"]},
            fields=["name", "employee", "employee_name", "face_encoding", "company", "department"]
        )

        if not employee_encodings:
            return {"success": False, "message": "No registered faces found. Please register your face first."}

        # Compare with all registered faces
        known_encodings = []
        employee_data_map = []
        for emp_encoding in employee_encodings:
            try:
                stored_encoding = np.array(json.loads(emp_encoding.face_encoding))
                known_encodings.append(stored_encoding)
                employee_data_map.append(emp_encoding)
            except Exception as e:
                frappe.log_error(f"Error loading encoding for {emp_encoding.employee}: {str(e)}")
                continue
        
        if not known_encodings:
            return {"success": False, "message": "Failed to load any known face encodings."}

        # Get distances
        distances = face_recognition.face_distance(known_encodings, captured_encoding)
        best_match_index = np.argmin(distances)
        best_distance = distances[best_match_index]
        
        # Calculate confidence
        confidence_threshold = (100 - settings.confidence_threshold) / 100.0
        confidence_percent = (1 - best_distance) * 100

        if best_distance <= confidence_threshold:
            best_match = employee_data_map[best_match_index]
            
            # Check for duplicate logs
            if not settings.allow_duplicate_checkin:
                recent_log = frappe.db.exists("Face Attendance Log", {
                    "employee": best_match.employee,
                    "log_type": log_type,
                    "log_time": [">", datetime.now() - timedelta(minutes=settings.min_time_between_logs)]
                })
                if recent_log:
                    return {"success": False, "message": f"You have already marked {log_type} recently. Please wait."}

            # Save captured image
            file_doc = save_face_image(image_bytes, best_match.employee)

            # Create attendance log
            log = frappe.get_doc({
                "doctype": "Face Attendance Log",
                "employee": best_match.employee,
                "employee_name": best_match.employee_name,
                "log_type": log_type,
                "log_time": datetime.now(),
                "captured_image": file_doc.file_url if file_doc else None,
                "confidence_score": confidence_percent,
                "device_id": device_id,
                "ip_address": frappe.local.request_ip if hasattr(frappe.local, 'request_ip') else None,
                "status": "Processed"
            })
            log.insert(ignore_permissions=True)

            # Auto create attendance if enabled
            if settings.auto_create_attendance:
                log.create_attendance() # This calls the method from face_attendance_log.py

            # Update last recognized time
            frappe.db.set_value("Employee Face Encoding", best_match.name, "last_recognized", datetime.now())
            frappe.db.commit()

            return {
                "success": True,
                "message": f"Welcome {best_match.employee_name}! {log_type} marked successfully.",
                "employee": best_match.employee,
                "employee_name": best_match.employee_name,
                "department": best_match.department,
                "company": best_match.company,
                "log_time": log.log_time,
                "confidence": round(confidence_percent, 2)
            }
        else:
            return {
                "success": False,
                "message": f"Face not recognized. Confidence: {round(confidence_percent, 2)}%",
                "confidence": round(confidence_percent, 2)
            }

    except Exception as e:
        frappe.log_error(f"Face Recognition Error: {str(e)}")
        return {"success": False, "message": "An error occurred during face recognition. Please try again."}

#
# FACE REGISTRATION API (Called from JS)
#

@frappe.whitelist()
def register_employee_face(employee, image_data):
    """
    Register or update employee face encoding
    Args:
        employee: Employee ID
        image_data: Base64 encoded image
    Returns:
        dict: Registration result
    """
    try:
        # Decode image
        image_bytes = base64.b64decode(image_data.split(',')[1] if ',' in image_data else image_data)
        image = Image.open(io.BytesIO(image_bytes))
        image_array = np.array(image)

        # Detect faces
        face_locations = face_recognition.face_locations(image_array)
        if not face_locations:
            return {"success": False, "message": "No face detected in the image."}
        if len(face_locations) > 1:
            return {"success": False, "message": "Multiple faces detected. Please upload image with single face."}

        # Generate encoding
        face_encodings = face_recognition.face_encodings(image_array, face_locations)
        if not face_encodings:
            return {"success": False, "message": "Could not generate face encoding."}
        
        encoding_list = face_encodings[0].tolist()

        # Save image file
        file_doc = save_face_image(image_bytes, employee, prefix="face_reg")

        # Check if encoding already exists
        existing = frappe.db.exists("Employee Face Encoding", {"employee": employee})
        if existing:
            doc = frappe.get_doc("Employee Face Encoding", existing)
            doc.face_image = file_doc.file_url
            doc.face_encoding = json.dumps(encoding_list)
            doc.encoding_date = datetime.now().date()
            doc.is_active = 1
            doc.save(ignore_permissions=True)
        else:
            doc = frappe.get_doc({
                "doctype": "Employee Face Encoding",
                "employee": employee,
                "face_image": file_doc.file_url,
                "face_encoding": json.dumps(encoding_list),
                "encoding_date": datetime.now().date(),
                "is_active": 1
            })
            doc.insert(ignore_permissions=True)
        
        frappe.db.commit()
        return {"success": True, "message": "Face registered successfully!", "encoding_id": doc.name}

    except Exception as e:
        frappe.log_error(f"Face Registration Error: {str(e)}")
        return {"success": False, "message": f"Error: {str(e)}"}


