"""
Alert Detection System for Universal Log Analyzer
Detects suspicious events in logs and generates alerts
"""

from datetime import datetime, timedelta
from typing import List, Dict, Any
import re


class AlertRule:
    """Base class for alert rules"""
    
    def __init__(self, severity: str, description: str):
        self.severity = severity  # LOW, MEDIUM, HIGH, CRITICAL
        self.description = description
    
    def check(self, log_entry: Dict[str, Any]) -> bool:
        """Check if log entry matches alert rule"""
        raise NotImplementedError


class SyslogAlertRules:
    """Alert rules for syslog entries"""
    
    @staticmethod
    def failed_login_attempt(log_entry: Dict[str, Any]) -> Dict[str, Any]:
        """Detect failed login attempts"""
        message = log_entry.get('message', '').lower()
        if any(keyword in message for keyword in ['failed password', 'authentication failure', 'failed login']):
            return {
                'type': 'failed_login',
                'severity': 'HIGH',
                'title': 'Failed Login Attempt Detected',
                'description': f"Failed login from {log_entry.get('hostname', 'unknown')}",
                'log_entry': log_entry,
                'timestamp': log_entry.get('timestamp')
            }
        return None
    
    @staticmethod
    def critical_error(log_entry: Dict[str, Any]) -> Dict[str, Any]:
        """Detect critical errors"""
        severity = log_entry.get('severity', '').upper()
        if severity in ['CRITICAL', 'EMERGENCY', 'ALERT']:
            return {
                'type': 'critical_error',
                'severity': 'CRITICAL',
                'title': 'Critical System Error',
                'description': log_entry.get('message', '')[:100],
                'log_entry': log_entry,
                'timestamp': log_entry.get('timestamp')
            }
        return None
    
    @staticmethod
    def out_of_memory(log_entry: Dict[str, Any]) -> Dict[str, Any]:
        """Detect out of memory conditions"""
        message = log_entry.get('message', '').lower()
        if 'out of memory' in message or 'oom' in message:
            return {
                'type': 'out_of_memory',
                'severity': 'CRITICAL',
                'title': 'Out of Memory Condition',
                'description': 'System running out of memory',
                'log_entry': log_entry,
                'timestamp': log_entry.get('timestamp')
            }
        return None
    
    @staticmethod
    def service_failure(log_entry: Dict[str, Any]) -> Dict[str, Any]:
        """Detect service failures"""
        message = log_entry.get('message', '').lower()
        if any(keyword in message for keyword in ['service failed', 'failed to start', 'crashed']):
            return {
                'type': 'service_failure',
                'severity': 'HIGH',
                'title': 'Service Failure Detected',
                'description': f"Service: {log_entry.get('service', 'unknown')}",
                'log_entry': log_entry,
                'timestamp': log_entry.get('timestamp')
            }
        return None


class USBAlertRules:
    """Alert rules for USB events"""
    
    # Whitelist of known safe devices (VID:PID)
    KNOWN_DEVICES = {
        'VID_0781&PID_5567',  # SanDisk Cruzer
        'VID_046D&PID_C52B',  # Logitech USB Receiver
        'VID_8087&PID_0AA7',  # Intel Bluetooth
        'VID_05AC&PID_12A8',  # Apple iPhone
    }
    
    @staticmethod
    def unknown_usb_device(log_entry: Dict[str, Any]) -> Dict[str, Any]:
        """Detect unknown/untrusted USB devices"""
        device_id = log_entry.get('device_id', '')
        action = log_entry.get('action', '').upper()
        
        if action == 'CONNECTED' and device_id not in USBAlertRules.KNOWN_DEVICES:
            # Check if it's truly unknown (not just missing from whitelist)
            vendor = log_entry.get('vendor', 'Unknown')
            if vendor == 'Unknown' or 'unknown' in device_id.lower():
                return {
                    'type': 'unknown_usb',
                    'severity': 'MEDIUM',
                    'title': 'Unknown USB Device Connected',
                    'description': f"Device ID: {device_id}",
                    'log_entry': log_entry,
                    'timestamp': log_entry.get('timestamp')
                }
        return None
    
    @staticmethod
    def rapid_usb_activity(log_entries: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Detect rapid USB connect/disconnect (potential USB attack)"""
        if len(log_entries) < 5:
            return None
        
        # Check last 5 entries within 1 minute
        recent = log_entries[-5:]
        timestamps = [e.get('timestamp') for e in recent if e.get('timestamp')]
        
        if len(timestamps) >= 5:
            time_diff = timestamps[-1] - timestamps[0]
            if time_diff < timedelta(minutes=1):
                return {
                    'type': 'rapid_usb_activity',
                    'severity': 'HIGH',
                    'title': 'Rapid USB Activity Detected',
                    'description': f'{len(recent)} USB events in {time_diff.seconds} seconds',
                    'log_entry': recent[-1],
                    'timestamp': recent[-1].get('timestamp')
                }
        return None


class NetworkAlertRules:
    """Alert rules for network logs"""
    
    # Common attack signatures
    SUSPICIOUS_PORTS = [23, 135, 137, 138, 139, 445, 1433, 3389]  # Telnet, SMB, RDP, etc.
    
    @staticmethod
    def port_scan_detection(log_entries: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Detect potential port scanning"""
        if len(log_entries) < 10:
            return None
        
        # Group by source IP
        from collections import defaultdict
        ip_activity = defaultdict(list)
        
        for entry in log_entries[-50:]:  # Check last 50 entries
            src_ip = entry.get('source_ip')
            if src_ip and src_ip != 'unknown':
                ip_activity[src_ip].append(entry)
        
        # Check if any IP has multiple connections to different ports
        for ip, entries in ip_activity.items():
            unique_ports = set(e.get('dest_port') for e in entries if e.get('dest_port'))
            if len(unique_ports) >= 5 and len(entries) >= 10:
                return {
                    'type': 'port_scan',
                    'severity': 'HIGH',
                    'title': 'Possible Port Scan Detected',
                    'description': f'IP {ip} accessed {len(unique_ports)} different ports',
                    'log_entry': entries[-1],
                    'timestamp': entries[-1].get('timestamp')
                }
        return None
    
    @staticmethod
    def suspicious_port_access(log_entry: Dict[str, Any]) -> Dict[str, Any]:
        """Detect access to commonly exploited ports"""
        dest_port = log_entry.get('dest_port')
        action = log_entry.get('action', '').upper()
        
        if dest_port in NetworkAlertRules.SUSPICIOUS_PORTS:
            if action in ['DENY', 'DROP', 'REJECT']:
                return {
                    'type': 'suspicious_port',
                    'severity': 'MEDIUM',
                    'title': 'Blocked Access to Suspicious Port',
                    'description': f"Port {dest_port} from {log_entry.get('source_ip', 'unknown')}",
                    'log_entry': log_entry,
                    'timestamp': log_entry.get('timestamp')
                }
        return None
    
    @staticmethod
    def repeated_blocked_attempts(log_entries: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Detect repeated blocked connection attempts from same IP"""
        if len(log_entries) < 5:
            return None
        
        from collections import Counter
        recent = log_entries[-20:]
        
        # Count blocked attempts by IP
        blocked_ips = Counter()
        for entry in recent:
            action = entry.get('action', '').upper()
            src_ip = entry.get('source_ip')
            if action in ['DENY', 'DROP', 'REJECT'] and src_ip:
                blocked_ips[src_ip] += 1
        
        # Alert if any IP has been blocked multiple times
        for ip, count in blocked_ips.items():
            if count >= 5:
                return {
                    'type': 'repeated_blocks',
                    'severity': 'HIGH',
                    'title': 'Repeated Blocked Connection Attempts',
                    'description': f'IP {ip} blocked {count} times',
                    'log_entry': recent[-1],
                    'timestamp': recent[-1].get('timestamp')
                }
        return None
    
    @staticmethod
    def external_ip_access(log_entry: Dict[str, Any]) -> Dict[str, Any]:
        """Detect access from external/public IPs"""
        src_ip = log_entry.get('source_ip', '')
        
        # Check if IP is external (not private)
        if src_ip and not any([
            src_ip.startswith('192.168.'),
            src_ip.startswith('10.'),
            src_ip.startswith('172.16.'),
            src_ip.startswith('127.'),
        ]):
            action = log_entry.get('action', '').upper()
            if action == 'ACCEPT':
                return {
                    'type': 'external_access',
                    'severity': 'MEDIUM',
                    'title': 'External IP Access Allowed',
                    'description': f'External IP {src_ip} accessed port {log_entry.get("dest_port")}',
                    'log_entry': log_entry,
                    'timestamp': log_entry.get('timestamp')
                }
        return None


class AlertDetector:
    """Main alert detection engine"""
    
    def __init__(self):
        self.alerts = []
        self.syslog_rules = [
            SyslogAlertRules.failed_login_attempt,
            SyslogAlertRules.critical_error,
            SyslogAlertRules.out_of_memory,
            SyslogAlertRules.service_failure,
        ]
        self.usb_rules = [
            USBAlertRules.unknown_usb_device,
        ]
        self.network_rules = [
            NetworkAlertRules.suspicious_port_access,
            NetworkAlertRules.external_ip_access,
        ]
    
    def analyze_logs(self, log_type: str, log_entries: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Analyze logs and detect alerts"""
        alerts = []
        
        if log_type == 'syslog':
            alerts.extend(self._analyze_syslog(log_entries))
        elif log_type == 'usb':
            alerts.extend(self._analyze_usb(log_entries))
        elif log_type == 'network':
            alerts.extend(self._analyze_network(log_entries))
        
        return alerts
    
    def _analyze_syslog(self, log_entries: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Analyze syslog entries"""
        alerts = []
        
        for entry in log_entries:
            for rule in self.syslog_rules:
                alert = rule(entry)
                if alert:
                    alerts.append(alert)
        
        return alerts
    
    def _analyze_usb(self, log_entries: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Analyze USB log entries"""
        alerts = []
        
        # Per-entry rules
        for entry in log_entries:
            for rule in self.usb_rules:
                alert = rule(entry)
                if alert:
                    alerts.append(alert)
        
        # Multi-entry rules
        rapid_activity = USBAlertRules.rapid_usb_activity(log_entries)
        if rapid_activity:
            alerts.append(rapid_activity)
        
        return alerts
    
    def _analyze_network(self, log_entries: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Analyze network log entries"""
        alerts = []
        
        # Per-entry rules
        for entry in log_entries:
            for rule in self.network_rules:
                alert = rule(entry)
                if alert:
                    alerts.append(alert)
        
        # Multi-entry rules
        port_scan = NetworkAlertRules.port_scan_detection(log_entries)
        if port_scan:
            alerts.append(port_scan)
        
        repeated_blocks = NetworkAlertRules.repeated_blocked_attempts(log_entries)
        if repeated_blocks:
            alerts.append(repeated_blocks)
        
        return alerts
    
    def get_alert_summary(self, alerts: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Get summary statistics for alerts"""
        if not alerts:
            return {
                'total': 0,
                'critical': 0,
                'high': 0,
                'medium': 0,
                'low': 0,
                'by_type': {}
            }
        
        from collections import Counter
        
        severity_count = Counter(a['severity'] for a in alerts)
        type_count = Counter(a['type'] for a in alerts)
        
        return {
            'total': len(alerts),
            'critical': severity_count.get('CRITICAL', 0),
            'high': severity_count.get('HIGH', 0),
            'medium': severity_count.get('MEDIUM', 0),
            'low': severity_count.get('LOW', 0),
            'by_type': dict(type_count),
            'recent': sorted(alerts, key=lambda x: x.get('timestamp') or datetime.min, reverse=True)[:10]
        }
