# website/backend/student/report.py
from flask import render_template, session, redirect, url_for, flash, request
from database import call_procedure, call_procedure_list
from website.backend.student import student_bp


# =====================================================
# ROUTE CHO BÁO CÁO
# =====================================================

@student_bp.route('/reports')
def reports():
    """Trang danh sách báo cáo"""
    if 'user' not in session or session.get('user_type') != 'student':
        flash('Vui lòng đăng nhập với tài khoản sinh viên!', 'warning')
        return redirect(url_for('auth.login'))  # ĐÃ SỬA
    
    student_id = session['user_id']
    reports = call_procedure_list('sp_Student_GetReports', [student_id])
    
    notifications = call_procedure_list('sp_GetNotifications', ['student', 5])
    notification_count = len(notifications) if notifications else 0
    
    data = {
        'user': session['user'],
        'reports': reports,
        'notifications': notifications,
        'notification_count': notification_count
    }
    
    return render_template('student/reports.html', **data)


@student_bp.route('/submit-report', methods=['GET', 'POST'])
def submit_report():
    """Trang nộp báo cáo"""
    if 'user' not in session or session.get('user_type') != 'student':
        flash('Vui lòng đăng nhập với tài khoản sinh viên!', 'warning')
        return redirect(url_for('auth.login'))  # ĐÃ SỬA
    
    if request.method == 'POST':
        student_id = session['user_id']
        position_id = request.form.get('position_id')
        report_type = request.form.get('report_type')
        report_week = request.form.get('report_week')
        title = request.form.get('title')
        content = request.form.get('content')
        file_path = request.form.get('file_path', '')
        
        result = call_procedure('sp_Student_SubmitReport', 
                               [student_id, position_id, report_type, report_week, title, content, file_path])
        
        if result and result.get('success'):
            flash(result.get('message'), 'success')
        else:
            flash(result.get('message', 'Nộp báo cáo thất bại!'), 'danger')
        
        return redirect(url_for('student_bp.reports'))
    
    # GET request: hiển thị form
    notifications = call_procedure_list('sp_GetNotifications', ['student', 5])
    notification_count = len(notifications) if notifications else 0
    
    data = {
        'user': session['user'],
        'notifications': notifications,
        'notification_count': notification_count
    }
    
    return render_template('student/report_form.html', **data)