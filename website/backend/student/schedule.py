# website/backend/student/schedule.py
from flask import render_template, session, redirect, url_for, flash
from database import call_procedure, call_procedure_list
from website.backend.student import student_bp


# =====================================================
# ROUTE CHO LỊCH THỰC TẬP
# =====================================================

@student_bp.route('/schedule')
def schedule():
    """Trang lịch thực tập"""
    if 'user' not in session or session.get('user_type') != 'student':
        flash('Vui lòng đăng nhập với tài khoản sinh viên!', 'warning')
        return redirect(url_for('auth.login'))  # ĐÃ SỬA
    
    student_id = session['user_id']
    schedule = call_procedure('sp_Student_GetSchedule', [student_id])
    
    notifications = call_procedure_list('sp_GetNotifications', ['student', 5])
    notification_count = len(notifications) if notifications else 0
    
    data = {
        'user': session['user'],
        'schedule': schedule,
        'notifications': notifications,
        'notification_count': notification_count
    }
    
    return render_template('student/schedule.html', **data)