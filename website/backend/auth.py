# website/backend/auth.py
from flask import Blueprint, render_template, session, request, redirect, url_for, flash
from database import call_procedure, call_procedure_list
from functools import wraps

# Tạo blueprint cho authentication
auth_bp = Blueprint('auth', __name__, url_prefix='/auth')

from website.backend.student import student_bp

@auth_bp.route('/')
def index():
    """Trang chủ - chuyển hướng theo user_type"""
    if 'user' in session:
        user_type = session.get('user_type')
        if user_type == 'student':
            return redirect(url_for('student_bp.dashboard'))
        # Tạm comment các role khác
        # elif user_type == 'lecturer':
        #     return redirect(url_for('lecturer_bp.dashboard'))
        # elif user_type == 'admin':
        #     return redirect(url_for('admin_bp.dashboard'))
        # elif user_type == 'company':
        #     return redirect(url_for('company_bp.dashboard'))
    return redirect(url_for('auth.login'))

def login_required(f):
    """Decorator yêu cầu đã đăng nhập"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user' not in session:
            flash('Vui lòng đăng nhập để tiếp tục!', 'warning')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Trang đăng nhập chung cho tất cả user"""
    if 'user' in session:
        user_type = session.get('user_type')
        if user_type == 'student':
            return redirect(url_for('student_bp.dashboard'))
        # Tạm comment các role khác
        elif user_type == 'lecturer':
            return redirect(url_for('lecturer_bp.dashboard'))
        # elif user_type == 'admin':
        #     return redirect(url_for('admin_bp.dashboard'))
        # elif user_type == 'company':
        #     return redirect(url_for('company_bp.dashboard'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user_type = request.form.get('user_type')
        
        user = None
        
        if user_type == 'student':
            user = call_procedure('sp_Student_Login', [username, password])
        # Tạm comment các role khác
        # elif user_type == 'lecturer':
        #     user = call_procedure('sp_Lecturer_Login', [username, password])
        # elif user_type == 'admin':
        #     user = call_procedure('sp_Admin_Login', [username, password])
        # elif user_type == 'company':
        #     user = call_procedure('sp_Company_Login', [username, password])
        
        if user:
            session['user'] = user
            session['user_id'] = user.get('student_id')
            session['user_name'] = user.get('student_name')
            session['user_type'] = user_type
            
            flash(f'Chào mừng {session["user_name"]}!', 'success')
            
            if user_type == 'student':
                return redirect(url_for('student_bp.dashboard'))
        else:
            flash('Sai tài khoản hoặc mật khẩu!', 'danger')
    
    return render_template('login.html')

@auth_bp.route('/logout')
@login_required
def logout():
    """Đăng xuất"""
    session.clear()
    flash('Đã đăng xuất!', 'info')
    return redirect(url_for('auth.login'))

@auth_bp.route('/change-password', methods=['GET', 'POST'])
@login_required
def change_password():
    """Đổi mật khẩu"""
    if request.method == 'POST':
        old_password = request.form.get('old_password')
        new_password = request.form.get('new_password')
        confirm_password = request.form.get('confirm_password')
        
        if new_password != confirm_password:
            flash('Mật khẩu xác nhận không khớp!', 'danger')
            return redirect(url_for('auth.change_password'))
        
        if len(new_password) < 6:
            flash('Mật khẩu mới phải có ít nhất 6 ký tự!', 'danger')
            return redirect(url_for('auth.change_password'))
        
        user_type = session.get('user_type')
        user_id = session.get('user_id')
        result = None
        
        if user_type == 'student':
            result = call_procedure('sp_Student_ChangePassword', [user_id, old_password, new_password])
        # Tạm comment các role khác
        # elif user_type == 'lecturer':
        #     result = call_procedure('sp_Lecturer_ChangePassword', [user_id, old_password, new_password])
        
        if result and result.get('success') == 1:
            flash(result.get('message', 'Đổi mật khẩu thành công!'), 'success')
            session.clear()
            return redirect(url_for('auth.login'))
        else:
            flash(result.get('message', 'Đổi mật khẩu thất bại!'), 'danger')
            return redirect(url_for('auth.change_password'))
    
    notifications = call_procedure_list('sp_GetNotifications', [session.get('user_type'), 5])
    notification_count = len(notifications) if notifications else 0
    
    user_profile = None
    user_type = session.get('user_type')
    user_id = session.get('user_id')
    
    if user_type == 'student':
        user_profile = call_procedure('sp_Student_GetProfile', [user_id])
    # Tạm comment các role khác
    # elif user_type == 'lecturer':
    #     user_profile = call_procedure('sp_Lecturer_GetProfile', [user_id])
    # elif user_type == 'company':
    #     user_profile = call_procedure('sp_Company_GetProfile', [user_id])
    else:
        user_profile = session.get('user')
    
    data = {
        'user': user_profile or session.get('user'),
        'notifications': notifications,
        'notification_count': notification_count
    }
    
    return render_template('change_password.html', **data)