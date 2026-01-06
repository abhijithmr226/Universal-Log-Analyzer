"""
Database Models for Universal Log Analyzer
"""

from app import db
from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

class User(UserMixin, db.Model):
    """User model for authentication"""
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_admin = db.Column(db.Boolean, default=False)
    
    # Relationship with uploaded logs
    uploaded_logs = db.relationship('LogFile', backref='uploader', lazy=True)
    
    def set_password(self, password):
        """Hash and set password"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Verify password"""
        return check_password_hash(self.password_hash, password)
    
    def __repr__(self):
        return f'<User {self.username}>'


class LogFile(db.Model):
    """Model for uploaded log files"""
    
    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(255), nullable=False)
    original_filename = db.Column(db.String(255), nullable=False)
    log_type = db.Column(db.String(50), nullable=False)  # syslog, usb, network
    file_size = db.Column(db.Integer)  # in bytes
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    
    # Statistics
    total_entries = db.Column(db.Integer, default=0)
    error_count = db.Column(db.Integer, default=0)
    warning_count = db.Column(db.Integer, default=0)
    
    def __repr__(self):
        return f'<LogFile {self.original_filename}>'


class ParsedLog(db.Model):
    """Model for storing parsed log entries (optional - for persistence)"""
    
    id = db.Column(db.Integer, primary_key=True)
    log_file_id = db.Column(db.Integer, db.ForeignKey('log_file.id'), nullable=False)
    log_type = db.Column(db.String(50), nullable=False)
    timestamp = db.Column(db.DateTime)
    raw_line = db.Column(db.Text)
    
    # Common fields
    severity = db.Column(db.String(20))
    message = db.Column(db.Text)
    
    # Network-specific fields
    source_ip = db.Column(db.String(45))
    dest_ip = db.Column(db.String(45))
    protocol = db.Column(db.String(20))
    source_port = db.Column(db.Integer)
    dest_port = db.Column(db.Integer)
    action = db.Column(db.String(50))
    
    # USB-specific fields
    device_id = db.Column(db.String(100))
    vendor_info = db.Column(db.String(255))
    usb_action = db.Column(db.String(50))
    
    # Syslog-specific fields
    service = db.Column(db.String(100))
    hostname = db.Column(db.String(255))
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<ParsedLog {self.log_type} - {self.timestamp}>'
