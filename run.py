"""
Universal Log Analyzer - Entry Point
A Flask-based web application for analyzing syslog, USB, and network logs.
"""

from app import create_app
import os

app = create_app()

if __name__ == '__main__':
    # Create necessary directories if they don't exist
    os.makedirs('uploads', exist_ok=True)
    os.makedirs('exports', exist_ok=True)
    
    # Run the application
    app.run(debug=True, host='0.0.0.0', port=5000)
