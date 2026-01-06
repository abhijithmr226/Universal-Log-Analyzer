"""
Automatic Log File Watcher
Monitors directories for new log files and processes them automatically
"""

import time
import os
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from app import db
from app.models import LogFile
from app.analyzers import SyslogAnalyzer, USBLogAnalyzer, NetworkLogAnalyzer
from app.elasticsearch_client import ElasticsearchClient
from datetime import datetime

class LogFileHandler(FileSystemEventHandler):
    """Handler for log file events"""
    
    def __init__(self, app, upload_folder):
        """
        Initialize the handler
        
        Args:
            app: Flask application instance
            upload_folder (str): Path to upload folder
        """
        self.app = app
        self.upload_folder = upload_folder
        self.es_client = ElasticsearchClient()
        
        self.analyzers = {
            'syslog': SyslogAnalyzer(),
            'usb': USBLogAnalyzer(),
            'network': NetworkLogAnalyzer()
        }
    
    def on_created(self, event):
        """Called when a file is created"""
        if event.is_directory:
            return
        
        # Only process .log and .txt files
        if not event.src_path.endswith(('.log', '.txt')):
            return
        
        print(f"🔍 New log file detected: {event.src_path}")
        
        # Wait a moment for file to finish writing
        time.sleep(2)
        
        # Process the file
        self.process_log_file(event.src_path)
    
    def on_modified(self, event):
        """Called when a file is modified"""
        if event.is_directory:
            return
        
        # For real-time log monitoring (tail -f behavior)
        if event.src_path.endswith(('.log', '.txt')):
            print(f"📝 Log file updated: {event.src_path}")
            # Could implement incremental processing here
    
    def detect_log_type(self, file_path):
        """
        Auto-detect log type from file content
        
        Args:
            file_path (str): Path to log file
        
        Returns:
            str: Detected log type or None
        """
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read(2048)  # Read first 2KB
            
            # Detection patterns
            if 'kernel:' in content or 'systemd:' in content or 'sshd:' in content:
                return 'syslog'
            elif 'usb' in content.lower() or 'vid' in content.lower():
                return 'usb'
            elif 'SRC=' in content or 'DST=' in content or 'PROTO=' in content:
                return 'network'
            
            return None
            
        except Exception as e:
            print(f"Error detecting log type: {e}")
            return None
    
    def process_log_file(self, file_path):
        """
        Process a log file automatically
        
        Args:
            file_path (str): Path to log file
        """
        with self.app.app_context():
            try:
                # Detect log type
                log_type = self.detect_log_type(file_path)
                
                if not log_type:
                    print(f"⚠️ Could not detect log type for {file_path}")
                    return
                
                print(f"✓ Detected log type: {log_type}")
                
                # Get file info
                filename = os.path.basename(file_path)
                file_size = os.path.getsize(file_path)
                
                # Create database entry
                log_file = LogFile(
                    filename=filename,
                    original_filename=filename,
                    log_type=log_type,
                    file_size=file_size,
                    uploaded_at=datetime.utcnow(),
                    parse_status='processing'
                )
                db.session.add(log_file)
                db.session.commit()
                
                print(f"💾 Created database entry (ID: {log_file.id})")
                
                # Parse the file
                analyzer = self.analyzers.get(log_type)
                if not analyzer:
                    print(f"⚠️ No analyzer found for {log_type}")
                    return
                
                # Read and parse logs
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    lines = f.readlines()
                
                parsed_logs = []
                for line_num, line in enumerate(lines, 1):
                    log_entry = analyzer.parse_line(line.strip(), line_num)
                    if log_entry:
                        parsed_logs.append(log_entry)
                
                print(f"✓ Parsed {len(parsed_logs)} log entries")
                
                # Index to Elasticsearch
                if parsed_logs:
                    indexed_count = self.es_client.bulk_index_logs(
                        parsed_logs, 
                        log_type, 
                        log_file.id
                    )
                    print(f"✓ Indexed {indexed_count} logs to Elasticsearch")
                
                # Update database status
                log_file.total_lines = len(lines)
                log_file.parse_status = 'completed'
                db.session.commit()
                
                print(f"✅ Successfully processed {filename}")
                
            except Exception as e:
                print(f"❌ Error processing {file_path}: {e}")
                if 'log_file' in locals():
                    log_file.parse_status = 'failed'
                    db.session.commit()

class LogWatcher:
    """Watches directories for new log files"""
    
    def __init__(self, app, watch_path):
        """
        Initialize the watcher
        
        Args:
            app: Flask application instance
            watch_path (str): Path to watch
        """
        self.app = app
        self.watch_path = watch_path
        self.observer = Observer()
        
        # Create handler
        self.handler = LogFileHandler(app, watch_path)
    
    def start(self):
        """Start watching for log files"""
        print(f"👁️ Starting log watcher on: {self.watch_path}")
        
        # Schedule observer
        self.observer.schedule(self.handler, self.watch_path, recursive=False)
        self.observer.start()
        
        print("✓ Log watcher started")
    
    def stop(self):
        """Stop watching"""
        print("🛑 Stopping log watcher...")
        self.observer.stop()
        self.observer.join()
        print("✓ Log watcher stopped")
    
    def run(self):
        """Run watcher in blocking mode"""
        self.start()
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            self.stop()

def start_log_watcher(app, watch_path):
    """
    Start the log watcher in a separate thread
    
    Args:
        app: Flask application instance
        watch_path (str): Path to watch
    """
    import threading
    
    watcher = LogWatcher(app, watch_path)
    
    def run_watcher():
        watcher.start()
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            watcher.stop()
    
    thread = threading.Thread(target=run_watcher, daemon=True)
    thread.start()
    
    print(f"✓ Log watcher thread started")
    
    return watcher
