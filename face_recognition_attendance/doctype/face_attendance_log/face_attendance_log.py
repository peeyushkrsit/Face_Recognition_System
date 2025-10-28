import frappe
from frappe.model.document import Document
from frappe.utils import getdate

class FaceAttendanceLog(Document):
    def after_insert(self):
        """Create attendance record after log is created"""
        if not self.attendance_created and self.status == "Processed":
            self.create_attendance()

    def create_attendance(self):
        """Create attendance record from face log"""
        try:
            # Check if attendance already exists for today
            attendance_date = getdate(self.log_time)
            existing_attendance = frappe.db.exists("Attendance", {
                "employee": self.employee,
                "attendance_date": attendance_date,
                "docstatus": ["!=", 2]
            })

            if existing_attendance:
                # Update existing attendance
                attendance = frappe.get_doc("Attendance", existing_attendance)
                if self.log_type == "OUT" and not attendance.out_time:
                    attendance.out_time = self.log_time
                    attendance.save(ignore_permissions=True)
                    self.db_set("attendance_reference", attendance.name)
                    self.db_set("attendance_created", 1)
                else:
                    # Already marked IN or OUT, mark as duplicate
                    self.db_set("status", "Duplicate")
                    self.db_set("remarks", "Attendance already marked for this time")
            else:
                # Create new attendance
                attendance = frappe.get_doc({
                    "doctype": "Attendance",
                    "employee": self.employee,
                    "attendance_date": attendance_date,
                    "status": "Present",
                    "in_time": self.log_time if self.log_type == "IN" else None,
                    "out_time": self.log_time if self.log_type == "OUT" else None,
                    "company": frappe.db.get_value("Employee", self.employee, "company")
                })
                attendance.insert(ignore_permissions=True)
                attendance.submit()
                self.db_set("attendance_reference", attendance.name)
                self.db_set("attendance_created", 1)
        
        except Exception as e:
            self.db_set("status", "Failed")
            self.db_set("remarks", str(e))
            frappe.log_error(f"Attendance Creation Failed: {str(e)}")

