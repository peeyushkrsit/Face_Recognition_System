import frappe
from frappe.model.document import Document
import face_recognition
import numpy as np
import json
import io
from PIL import Image

class EmployeeFaceEncoding(Document):
    def validate(self):
        """Generate face encoding when image is uploaded"""
        if self.face_image and (not self.face_encoding or self.is_new()):
            self.generate_face_encoding()

    def generate_face_encoding(self):
        """Generate and store face encoding from uploaded image"""
        try:
            # Get the image file
            file_doc = frappe.get_doc("File", {"file_url": self.face_image})
            file_content = file_doc.get_content()

            # Load image
            image = Image.open(io.BytesIO(file_content))
            image_array = np.array(image)

            # Detect faces
            face_locations = face_recognition.face_locations(image_array)

            if not face_locations:
                frappe.throw("No face detected in the image. Please upload a clear face photo.")
            
            if len(face_locations) > 1:
                frappe.throw("Multiple faces detected. Please upload an image with only one face.")

            # Generate encoding
            face_encodings = face_recognition.face_encodings(image_array, face_locations)
            
            if face_encodings:
                # Convert numpy array to list and store as JSON
                encoding_list = face_encodings[0].tolist()
                self.face_encoding = json.dumps(encoding_list)
                frappe.msgprint("Face encoding generated successfully!", alert=True)
            else:
                frappe.throw("Failed to generate face encoding. Please try another image.")
        
        except Exception as e:
            frappe.throw(f"Error processing face image: {str(e)}")

    def get_encoding_array(self):
        """Convert stored encoding back to numpy array"""
        if self.face_encoding:
            return np.array(json.loads(self.face_encoding))
        return None

