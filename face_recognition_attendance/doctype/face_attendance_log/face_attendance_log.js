frappe.ui.form.on('Face Attendance Log', {
    refresh: function(frm) {
        if (frm.doc.attendance_reference && !frm.is_new()) {
            frm.add_custom_button(__('View Attendance'), function() {
                frappe.set_route("Form", "Attendance", frm.doc.attendance_reference);
            });
        }
    }
});

