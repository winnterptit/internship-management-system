# app.py
from flask import Flask, redirect, url_for
from database import call_procedure, call_procedure_list

app = Flask(__name__, template_folder='website/templates', static_folder='website/static')
app.secret_key = 'your-secret-key-here'

# Import và đăng ký blueprint
from website.backend.auth import auth_bp
from website.backend.notifications import notifications_bp
from website.backend.student import student_bp

# Đăng ký blueprint
# auth_bp đã có url_prefix='/auth' trong file auth.py
app.register_blueprint(auth_bp)

# notifications_bp đã có url_prefix='/notifications' trong file notifications.py
app.register_blueprint(notifications_bp)

# student_bp đã có url_prefix='/student' trong file __init__.py của student
app.register_blueprint(student_bp)

@app.route('/')
def home():
    return redirect(url_for('auth.index'))  # Chuyển đến /auth/

if __name__ == '__main__':
    app.run(debug=True)