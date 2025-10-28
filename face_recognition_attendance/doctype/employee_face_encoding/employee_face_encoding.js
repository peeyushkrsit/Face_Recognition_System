frappe.ui.form.on('Employee Face Encoding', {
    refresh: function(frm) {
        if (!frm.is_new()) {
            frm.add_custom_button(__('Test Recognition'), function() {
                frappe.prompt({
                    label: 'Upload Test Image',
                    fieldname: 'test_image',
                    fieldtype: 'Attach Image'
                }, function(values) {
                    frappe.call({
                        method: 'face_recognition_attendance.api.attendance_api.test_face_match',
                        args: {
                            encoding_id: frm.doc.name,
                            test_image: values.test_image
                        },
                        callback: function(r) {
                            if (r.message && r.message.success) {
                                frappe.msgprint(__('Match Score: ' + r.message.confidence + '%'));
                            } else {
                                frappe.msgprint(r.message.message || __('No match found'));
                            }
                        }
                    });
                });
            });
        }

        frm.add_custom_button(__('Capture from Camera'), function() {
            show_camera_dialog(frm);
        });
    }
});

function show_camera_dialog(frm) {
    let d = new frappe.ui.Dialog({
        title: 'Capture Face Photo',
        fields: [
            { fieldtype: 'HTML', fieldname: 'camera_html' }
        ],
        primary_action_label: 'Capture',
        primary_action: function() {
            capture_face_image(frm, d);
        }
    });

    d.fields_dict.camera_html.$wrapper.html(`
        <div class="camera-wrapper">
            <video id="camera-stream" autoplay playsinline style="width:100%;"></video>
            <canvas id="camera-canvas" style="display:none;"></canvas>
        </div>
    `);
    d.show();

    navigator.mediaDevices.getUserMedia({ video: { facingMode: 'user' } })
        .then(stream => {
            document.getElementById('camera-stream').srcObject = stream;
        });
}

function capture_face_image(frm, dialog) {
    const video = document.getElementById('camera-stream');
    const canvas = document.getElementById('camera-canvas');
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    canvas.getContext('2d').drawImage(video, 0, 0);
    const imageData = canvas.toDataURL('image/jpeg');

    // Stop the camera stream
    video.srcObject.getTracks().forEach(track => track.stop());

    frappe.call({
        method: 'face_recognition_attendance.api.attendance_api.register_employee_face',
        args: {
            employee: frm.doc.employee,
            image_data: imageData
        },
        callback: function(r) {
            if (r.message && r.message.success) {
                frappe.msgprint(__('Face registered successfully!'));
                frm.reload_doc();
                dialog.hide();
            } else {
                frappe.msgprint(__('Error: ' + (r.message.message || "Unknown error")));
            }
        }
    });
}

