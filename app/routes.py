"""
Flask Routes for Universal Log Analyzer
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, send_file, session
from werkzeug.utils import secure_filename
from app.analyzers import analyze_log_file, LogDetector
from app.models import LogFile, User
from app.alerts import AlertDetector
from app.pdf_generator import PDFReportGenerator
from app.system_monitor import SystemMonitor
from app import db
import os
import json
import pandas as pd
from datetime import datetime, timedelta
import plotly
import plotly.graph_objs as go
from collections import Counter

main = Blueprint('main', __name__)

def allowed_file(filename):
    """Check if file extension is allowed"""
    ALLOWED_EXTENSIONS = {'log', 'txt', 'csv'}
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@main.route('/')
def index():
    """Home page"""
    # Get statistics
    total_files = LogFile.query.count()
    
    # Get recent uploads
    recent_files = LogFile.query.order_by(LogFile.uploaded_at.desc()).limit(5).all()
    
    # Log type distribution
    log_types = db.session.query(LogFile.log_type, db.func.count(LogFile.id)).group_by(LogFile.log_type).all()
    
    return render_template('index.html', 
                         total_files=total_files,
                         recent_files=recent_files,
                         log_types=dict(log_types))


@main.route('/upload', methods=['GET', 'POST'])
def upload():
    """Upload log files"""
    if request.method == 'POST':
        # Check if file is present
        if 'file' not in request.files:
            flash('No file selected', 'error')
            return redirect(request.url)
        
        file = request.files['file']
        
        if file.filename == '':
            flash('No file selected', 'error')
            return redirect(request.url)
        
        if file and allowed_file(file.filename):
            # Secure the filename
            original_filename = secure_filename(file.filename)
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"{timestamp}_{original_filename}"
            
            # Save file
            upload_folder = os.path.join(os.getcwd(), 'uploads')
            os.makedirs(upload_folder, exist_ok=True)
            filepath = os.path.join(upload_folder, filename)
            file.save(filepath)
            
            # Detect log type
            log_type = request.form.get('log_type', 'auto')
            if log_type == 'auto':
                log_type = LogDetector.detect_log_type(filepath)
            
            # Get file size
            file_size = os.path.getsize(filepath)
            
            # Analyze the file to get statistics
            try:
                _, parsed_logs, df = analyze_log_file(filepath, log_type)
                total_entries = len(parsed_logs)
                
                # Count errors and warnings
                error_count = 0
                warning_count = 0
                
                if log_type == 'syslog' and 'severity' in df.columns:
                    error_count = len(df[df['severity'].isin(['ERROR', 'CRITICAL', 'EMERGENCY', 'ALERT'])])
                    warning_count = len(df[df['severity'] == 'WARNING'])
                
            except Exception as e:
                print(f"Error analyzing file: {e}")
                total_entries = 0
                error_count = 0
                warning_count = 0
            
            # Save to database
            log_file = LogFile(
                filename=filename,
                original_filename=original_filename,
                log_type=log_type,
                file_size=file_size,
                total_entries=total_entries,
                error_count=error_count,
                warning_count=warning_count
            )
            db.session.add(log_file)
            db.session.commit()
            
            flash(f'File "{original_filename}" uploaded successfully! Detected as {log_type} log.', 'success')
            return redirect(url_for('main.dashboard', file_id=log_file.id))
        else:
            flash('Invalid file type. Please upload .log, .txt, or .csv files.', 'error')
            return redirect(request.url)
    
    return render_template('upload.html')


@main.route('/dashboard')
@main.route('/dashboard/<int:file_id>')
def dashboard(file_id=None):
    """Dashboard with analytics"""
    
    # Get all uploaded files
    all_files = LogFile.query.order_by(LogFile.uploaded_at.desc()).all()
    
    if not all_files:
        flash('No log files uploaded yet. Please upload a file first.', 'info')
        return redirect(url_for('main.upload'))
    
    # Select file to analyze
    if file_id:
        selected_file = LogFile.query.get_or_404(file_id)
    else:
        selected_file = all_files[0]
    
    # Load and analyze the file
    filepath = os.path.join(os.getcwd(), 'uploads', selected_file.filename)
    
    try:
        log_type, parsed_logs, df = analyze_log_file(filepath, selected_file.log_type)
        
        # Store in session for filtering/export
        session['current_file_id'] = selected_file.id
        session['parsed_logs'] = parsed_logs[:1000]  # Limit to 1000 for session storage
        
        # Generate visualizations
        charts = generate_charts(df, log_type)
        
        # Get summary statistics
        stats = get_summary_stats(df, log_type)
        
        # Get sample logs (first 100)
        sample_logs = parsed_logs[:100]
        
        return render_template('dashboard.html',
                             selected_file=selected_file,
                             all_files=all_files,
                             log_type=log_type,
                             charts=charts,
                             stats=stats,
                             sample_logs=sample_logs,
                             total_logs=len(parsed_logs))
    
    except Exception as e:
        flash(f'Error loading log file: {str(e)}', 'error')
        return redirect(url_for('main.index'))


@main.route('/search', methods=['POST'])
def search():
    """Search and filter logs"""
    file_id = request.form.get('file_id')
    search_query = request.form.get('query', '')
    log_level = request.form.get('log_level', 'all')
    start_date = request.form.get('start_date')
    end_date = request.form.get('end_date')
    
    # Get the file
    log_file = LogFile.query.get_or_404(file_id)
    filepath = os.path.join(os.getcwd(), 'uploads', log_file.filename)
    
    # Analyze file
    log_type, parsed_logs, df = analyze_log_file(filepath, log_file.log_type)
    
    # Filter by search query
    if search_query:
        if log_type == 'syslog':
            df = df[df['message'].str.contains(search_query, case=False, na=False) | 
                   df['service'].str.contains(search_query, case=False, na=False)]
        elif log_type == 'network':
            df = df[(df['source_ip'].astype(str).str.contains(search_query, case=False, na=False)) | 
                   (df['dest_ip'].astype(str).str.contains(search_query, case=False, na=False))]
        elif log_type == 'usb':
            df = df[df['device_id'].str.contains(search_query, case=False, na=False) | 
                   df['vendor'].str.contains(search_query, case=False, na=False)]
    
    # Filter by log level (for syslog)
    if log_level != 'all' and 'severity' in df.columns:
        df = df[df['severity'] == log_level.upper()]
    
    # Filter by date range
    if start_date and 'timestamp' in df.columns:
        start = datetime.strptime(start_date, '%Y-%m-%d')
        df = df[df['timestamp'] >= start]
    
    if end_date and 'timestamp' in df.columns:
        end = datetime.strptime(end_date, '%Y-%m-%d') + timedelta(days=1)
        df = df[df['timestamp'] < end]
    
    # Convert to list of dicts
    filtered_logs = df.to_dict('records')
    
    return jsonify({
        'total': len(filtered_logs),
        'logs': filtered_logs[:500]  # Limit response
    })


@main.route('/export/<int:file_id>')
def export(file_id):
    """Export logs page"""
    log_file = LogFile.query.get_or_404(file_id)
    return render_template('export.html', log_file=log_file)


@main.route('/export/<int:file_id>/<format>')
def download_export(file_id, format):
    """Download exported logs"""
    log_file = LogFile.query.get_or_404(file_id)
    filepath = os.path.join(os.getcwd(), 'uploads', log_file.filename)
    
    # Analyze file
    log_type, parsed_logs, df = analyze_log_file(filepath, log_file.log_type)
    
    # Create export directory
    export_dir = os.path.join(os.getcwd(), 'exports')
    os.makedirs(export_dir, exist_ok=True)
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    
    if format == 'csv':
        export_path = os.path.join(export_dir, f'export_{timestamp}.csv')
        df.to_csv(export_path, index=False)
        return send_file(export_path, as_attachment=True, download_name=f'{log_file.original_filename}_export.csv')
    
    elif format == 'json':
        export_path = os.path.join(export_dir, f'export_{timestamp}.json')
        df.to_json(export_path, orient='records', date_format='iso', indent=2)
        return send_file(export_path, as_attachment=True, download_name=f'{log_file.original_filename}_export.json')
    
    elif format == 'excel':
        export_path = os.path.join(export_dir, f'export_{timestamp}.xlsx')
        df.to_excel(export_path, index=False, engine='openpyxl')
        return send_file(export_path, as_attachment=True, download_name=f'{log_file.original_filename}_export.xlsx')
    
    elif format == 'pdf':
        # Generate PDF report
        export_path = os.path.join(export_dir, f'report_{timestamp}.pdf')
        
        # Get alerts
        alert_detector = AlertDetector()
        alerts = alert_detector.analyze_logs(log_file.log_type, parsed_logs)
        
        # Generate report
        pdf_gen = PDFReportGenerator()
        log_info = {
            'original_filename': log_file.original_filename,
            'log_type': log_file.log_type,
            'uploaded_at': log_file.uploaded_at.strftime('%Y-%m-%d %H:%M:%S'),
            'total_entries': log_file.total_entries
        }
        
        stats = get_summary_stats(df, log_file.log_type)
        sample_logs_for_pdf = parsed_logs[:50]
        
        pdf_gen.generate_report(log_info, stats, alerts, log_file.log_type, sample_logs_for_pdf, export_path)
        
        return send_file(export_path, as_attachment=True, download_name=f'{log_file.original_filename}_report.pdf')
    
    else:
        flash('Invalid export format', 'error')
        return redirect(url_for('main.export', file_id=file_id))


@main.route('/delete/<int:file_id>', methods=['POST'])
def delete_file(file_id):
    """Delete a log file"""
    log_file = LogFile.query.get_or_404(file_id)
    
    # Delete physical file
    filepath = os.path.join(os.getcwd(), 'uploads', log_file.filename)
    if os.path.exists(filepath):
        os.remove(filepath)
    
    # Delete from database
    db.session.delete(log_file)
    db.session.commit()
    
    flash(f'File "{log_file.original_filename}" deleted successfully', 'success')
    return redirect(url_for('main.index'))


@main.route('/api/stats/<int:file_id>')
def api_stats(file_id):
    """API endpoint for statistics"""
    log_file = LogFile.query.get_or_404(file_id)
    filepath = os.path.join(os.getcwd(), 'uploads', log_file.filename)
    
    try:
        log_type, parsed_logs, df = analyze_log_file(filepath, log_file.log_type)
        stats = get_summary_stats(df, log_type)
        return jsonify(stats)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@main.route('/alerts')
@main.route('/alerts/<int:file_id>')
def alerts_page(file_id=None):
    """Security alerts dashboard"""
    all_files = LogFile.query.order_by(LogFile.uploaded_at.desc()).all()
    
    if not all_files:
        flash('No log files uploaded yet. Please upload a file first.', 'info')
        return redirect(url_for('main.upload'))
    
    if file_id:
        selected_file = LogFile.query.get_or_404(file_id)
    else:
        selected_file = all_files[0]
    
    # Load and analyze the file
    filepath = os.path.join(os.getcwd(), 'uploads', selected_file.filename)
    
    try:
        log_type, parsed_logs, df = analyze_log_file(filepath, selected_file.log_type)
        
        # Detect alerts
        alert_detector = AlertDetector()
        alerts = alert_detector.analyze_logs(log_type, parsed_logs)
        alert_summary = alert_detector.get_alert_summary(alerts)
        
        return render_template('alerts.html',
                             selected_file=selected_file,
                             all_files=all_files,
                             log_type=log_type,
                             alerts=alerts,
                             alert_summary=alert_summary,
                             total_logs=len(parsed_logs))
    
    except Exception as e:
        flash(f'Error loading log file: {str(e)}', 'error')
        return redirect(url_for('main.index'))


@main.route('/monitor')
@main.route('/monitor/<int:file_id>')
def monitor(file_id=None):
    """Real-time log monitoring page"""
    all_files = LogFile.query.order_by(LogFile.uploaded_at.desc()).all()
    
    if not all_files:
        flash('No log files uploaded yet. Please upload a file first.', 'info')
        return redirect(url_for('main.upload'))
    
    if file_id:
        selected_file = LogFile.query.get_or_404(file_id)
    else:
        selected_file = all_files[0]
    
    return render_template('monitor.html',
                         selected_file=selected_file,
                         all_files=all_files)


@main.route('/api/monitor/<int:file_id>')
def api_monitor(file_id):
    """API endpoint for real-time monitoring"""
    log_file = LogFile.query.get_or_404(file_id)
    filepath = os.path.join(os.getcwd(), 'uploads', log_file.filename)
    
    # Get the last N lines (simulating tail)
    lines_count = request.args.get('lines', 20, type=int)
    
    try:
        log_type, parsed_logs, df = analyze_log_file(filepath, log_file.log_type)
        
        # Get recent logs
        recent_logs = parsed_logs[-lines_count:] if len(parsed_logs) > lines_count else parsed_logs
        
        # Detect alerts in recent logs
        alert_detector = AlertDetector()
        recent_alerts = alert_detector.analyze_logs(log_type, recent_logs)
        
        return jsonify({
            'logs': recent_logs,
            'alerts': recent_alerts,
            'total_count': len(parsed_logs)
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# Helper functions

def generate_charts(df, log_type):
    """Generate Plotly charts based on log type"""
    charts = {}
    
    if df.empty:
        return charts
    
    try:
        if log_type == 'syslog' and 'severity' in df.columns:
            # Severity distribution
            severity_counts = df['severity'].value_counts()
            fig = go.Figure(data=[go.Bar(x=severity_counts.index, y=severity_counts.values)])
            fig.update_layout(title='Log Severity Distribution', xaxis_title='Severity', yaxis_title='Count')
            charts['severity'] = json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)
            
            # Timeline
            if 'timestamp' in df.columns:
                df_time = df.dropna(subset=['timestamp'])
                if not df_time.empty:
                    df_time['date'] = pd.to_datetime(df_time['timestamp']).dt.date
                    daily_counts = df_time.groupby('date').size()
                    fig = go.Figure(data=[go.Scatter(x=daily_counts.index, y=daily_counts.values, mode='lines+markers')])
                    fig.update_layout(title='Log Events Over Time', xaxis_title='Date', yaxis_title='Event Count')
                    charts['timeline'] = json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)
        
        elif log_type == 'usb' and 'action' in df.columns:
            # USB action distribution
            action_counts = df['action'].value_counts()
            fig = go.Figure(data=[go.Pie(labels=action_counts.index, values=action_counts.values)])
            fig.update_layout(title='USB Events Distribution')
            charts['usb_actions'] = json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)
            
            # Top devices
            if 'device_id' in df.columns:
                top_devices = df['device_id'].value_counts().head(10)
                fig = go.Figure(data=[go.Bar(x=top_devices.values, y=top_devices.index, orientation='h')])
                fig.update_layout(title='Top 10 USB Devices', xaxis_title='Count', yaxis_title='Device ID')
                charts['top_devices'] = json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)
        
        elif log_type == 'network':
            # Protocol distribution
            if 'protocol' in df.columns:
                protocol_counts = df['protocol'].value_counts()
                fig = go.Figure(data=[go.Pie(labels=protocol_counts.index, values=protocol_counts.values)])
                fig.update_layout(title='Network Protocol Distribution')
                charts['protocols'] = json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)
            
            # Top source IPs
            if 'source_ip' in df.columns:
                top_ips = df['source_ip'].value_counts().head(10)
                fig = go.Figure(data=[go.Bar(x=top_ips.values, y=top_ips.index, orientation='h')])
                fig.update_layout(title='Top 10 Source IPs', xaxis_title='Count', yaxis_title='IP Address')
                charts['top_ips'] = json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)
            
            # Action distribution
            if 'action' in df.columns:
                action_counts = df['action'].value_counts()
                fig = go.Figure(data=[go.Bar(x=action_counts.index, y=action_counts.values)])
                fig.update_layout(title='Firewall Actions', xaxis_title='Action', yaxis_title='Count')
                charts['actions'] = json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)
    
    except Exception as e:
        print(f"Error generating charts: {e}")
    
    return charts


def get_summary_stats(df, log_type):
    """Get summary statistics for dashboard"""
    stats = {
        'total_entries': len(df),
        'log_type': log_type
    }
    
    if df.empty:
        return stats
    
    try:
        # Common stats
        if 'timestamp' in df.columns:
            df_time = df.dropna(subset=['timestamp'])
            if not df_time.empty:
                stats['earliest_log'] = df_time['timestamp'].min().strftime('%Y-%m-%d %H:%M:%S')
                stats['latest_log'] = df_time['timestamp'].max().strftime('%Y-%m-%d %H:%M:%S')
        
        # Syslog-specific stats
        if log_type == 'syslog':
            if 'severity' in df.columns:
                stats['critical_count'] = len(df[df['severity'].isin(['CRITICAL', 'EMERGENCY', 'ALERT'])])
                stats['error_count'] = len(df[df['severity'] == 'ERROR'])
                stats['warning_count'] = len(df[df['severity'] == 'WARNING'])
            
            if 'service' in df.columns:
                stats['unique_services'] = df['service'].nunique()
                stats['top_service'] = df['service'].value_counts().index[0] if len(df) > 0 else 'N/A'
        
        # USB-specific stats
        elif log_type == 'usb':
            if 'device_id' in df.columns:
                stats['unique_devices'] = df['device_id'].nunique()
            if 'action' in df.columns:
                stats['connections'] = len(df[df['action'] == 'CONNECTED'])
                stats['disconnections'] = len(df[df['action'] == 'DISCONNECTED'])
        
        # Network-specific stats
        elif log_type == 'network':
            if 'source_ip' in df.columns:
                stats['unique_source_ips'] = df['source_ip'].nunique()
            if 'dest_ip' in df.columns:
                stats['unique_dest_ips'] = df['dest_ip'].nunique()
            if 'action' in df.columns:
                stats['blocked_count'] = len(df[df['action'].isin(['DROP', 'DENY', 'REJECT'])])
                stats['allowed_count'] = len(df[df['action'] == 'ACCEPT'])
            if 'protocol' in df.columns:
                stats['top_protocol'] = df['protocol'].value_counts().index[0] if len(df) > 0 else 'N/A'
    
    except Exception as e:
        print(f"Error calculating stats: {e}")
    
    return stats


@main.route('/system-monitor')
def system_monitor_page():
    """System monitoring page"""
    return render_template('system_monitor.html')


@main.route('/api/system-monitor')
def api_system_monitor():
    """API endpoint for real-time system monitoring"""
    try:
        monitor = SystemMonitor()
        snapshot = monitor.get_full_snapshot()
        return jsonify(snapshot)
    except Exception as e:
        return jsonify({'error': str(e)}), 500
