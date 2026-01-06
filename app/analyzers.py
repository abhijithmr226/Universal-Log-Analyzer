"""
Log Parsing and Analysis Module
Handles parsing of syslog, USB logs, and network logs
"""

import re
from datetime import datetime
from typing import List, Dict, Any
import pandas as pd


class LogAnalyzer:
    """Base class for log analysis"""
    
    def __init__(self):
        self.parsed_logs = []
    
    def parse_file(self, filepath: str) -> List[Dict[str, Any]]:
        """Parse log file - to be implemented by subclasses"""
        raise NotImplementedError
    
    def to_dataframe(self) -> pd.DataFrame:
        """Convert parsed logs to pandas DataFrame"""
        return pd.DataFrame(self.parsed_logs)


class SyslogAnalyzer(LogAnalyzer):
    """Analyzer for syslog format logs"""
    
    # Common syslog patterns
    SYSLOG_PATTERN = re.compile(
        r'(?P<month>\w{3})\s+(?P<day>\d{1,2})\s+(?P<time>\d{2}:\d{2}:\d{2})\s+'
        r'(?P<hostname>\S+)\s+(?P<service>\S+?)(?:\[(?P<pid>\d+)\])?:\s+'
        r'(?P<message>.*)',
        re.IGNORECASE
    )
    
    SYSLOG_BSD_PATTERN = re.compile(
        r'<(?P<priority>\d+)>(?P<timestamp>.+?)\s+(?P<hostname>\S+)\s+'
        r'(?P<service>\S+?)(?:\[(?P<pid>\d+)\])?:\s+(?P<message>.*)',
        re.IGNORECASE
    )
    
    SEVERITY_MAP = {
        'emerg': 'EMERGENCY',
        'alert': 'ALERT',
        'crit': 'CRITICAL',
        'err': 'ERROR',
        'error': 'ERROR',
        'warn': 'WARNING',
        'warning': 'WARNING',
        'notice': 'NOTICE',
        'info': 'INFO',
        'debug': 'DEBUG'
    }
    
    def parse_file(self, filepath: str) -> List[Dict[str, Any]]:
        """Parse syslog file"""
        self.parsed_logs = []
        current_year = datetime.now().year
        
        try:
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                for line_num, line in enumerate(f, 1):
                    line = line.strip()
                    if not line:
                        continue
                    
                    parsed = self._parse_line(line, current_year, line_num)
                    if parsed:
                        self.parsed_logs.append(parsed)
        except Exception as e:
            print(f"Error parsing syslog file: {e}")
        
        return self.parsed_logs
    
    def _parse_line(self, line: str, year: int, line_num: int) -> Dict[str, Any]:
        """Parse a single syslog line"""
        
        # Try standard syslog format
        match = self.SYSLOG_PATTERN.match(line)
        if match:
            data = match.groupdict()
            timestamp_str = f"{year} {data['month']} {data['day']} {data['time']}"
            
            try:
                timestamp = datetime.strptime(timestamp_str, '%Y %b %d %H:%M:%S')
            except ValueError:
                timestamp = None
            
            # Detect severity from message
            severity = self._detect_severity(data['message'])
            
            return {
                'line_number': line_num,
                'timestamp': timestamp,
                'hostname': data['hostname'],
                'service': data['service'],
                'pid': data.get('pid'),
                'severity': severity,
                'message': data['message'],
                'raw_line': line
            }
        
        # Try BSD syslog format
        match = self.SYSLOG_BSD_PATTERN.match(line)
        if match:
            data = match.groupdict()
            severity = self._priority_to_severity(data.get('priority', '6'))
            
            return {
                'line_number': line_num,
                'timestamp': self._parse_timestamp(data['timestamp']),
                'hostname': data['hostname'],
                'service': data['service'],
                'pid': data.get('pid'),
                'severity': severity,
                'message': data['message'],
                'raw_line': line
            }
        
        # Fallback: unstructured log
        return {
            'line_number': line_num,
            'timestamp': None,
            'hostname': 'unknown',
            'service': 'unknown',
            'pid': None,
            'severity': 'INFO',
            'message': line,
            'raw_line': line
        }
    
    def _detect_severity(self, message: str) -> str:
        """Detect severity level from message content"""
        message_lower = message.lower()
        
        for keyword, severity in self.SEVERITY_MAP.items():
            if keyword in message_lower:
                return severity
        
        # Check for common error indicators
        if any(word in message_lower for word in ['fail', 'error', 'exception']):
            return 'ERROR'
        if any(word in message_lower for word in ['warn', 'warning']):
            return 'WARNING'
        
        return 'INFO'
    
    def _priority_to_severity(self, priority: str) -> str:
        """Convert syslog priority to severity"""
        try:
            pri = int(priority)
            severity_num = pri & 0x07
            severity_levels = ['EMERGENCY', 'ALERT', 'CRITICAL', 'ERROR', 
                             'WARNING', 'NOTICE', 'INFO', 'DEBUG']
            return severity_levels[severity_num] if severity_num < 8 else 'INFO'
        except:
            return 'INFO'
    
    def _parse_timestamp(self, ts_str: str) -> datetime:
        """Parse various timestamp formats"""
        formats = [
            '%Y-%m-%dT%H:%M:%S',
            '%Y-%m-%d %H:%M:%S',
            '%b %d %H:%M:%S',
        ]
        
        for fmt in formats:
            try:
                return datetime.strptime(ts_str, fmt)
            except ValueError:
                continue
        
        return None


class USBLogAnalyzer(LogAnalyzer):
    """Analyzer for USB event logs"""
    
    # USB log patterns
    USB_PATTERN = re.compile(
        r'(?P<timestamp>\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2})\s+'
        r'(?P<action>Connected|Disconnected|Removed|Inserted)\s+'
        r'(?:USB\s+)?Device\s+(?:ID\s+)?(?P<device_id>\S+)\s*'
        r'(?:Vendor:\s*(?P<vendor>[^,\n]+))?\s*'
        r'(?:Product:\s*(?P<product>[^\n]+))?',
        re.IGNORECASE
    )
    
    WINDOWS_USB_PATTERN = re.compile(
        r'(?P<timestamp>\d{1,2}/\d{1,2}/\d{4}\s+\d{1,2}:\d{2}:\d{2}\s+[AP]M)\s+'
        r'(?P<event_id>\d+)\s+'
        r'(?P<source>\S+)\s+'
        r'(?P<message>.*)',
        re.IGNORECASE
    )
    
    def parse_file(self, filepath: str) -> List[Dict[str, Any]]:
        """Parse USB log file"""
        self.parsed_logs = []
        
        try:
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                for line_num, line in enumerate(f, 1):
                    line = line.strip()
                    if not line:
                        continue
                    
                    parsed = self._parse_line(line, line_num)
                    if parsed:
                        self.parsed_logs.append(parsed)
        except Exception as e:
            print(f"Error parsing USB log file: {e}")
        
        return self.parsed_logs
    
    def _parse_line(self, line: str, line_num: int) -> Dict[str, Any]:
        """Parse a single USB log line"""
        
        # Try standard USB log format
        match = self.USB_PATTERN.match(line)
        if match:
            data = match.groupdict()
            
            try:
                timestamp = datetime.strptime(data['timestamp'], '%Y-%m-%d %H:%M:%S')
            except ValueError:
                timestamp = None
            
            return {
                'line_number': line_num,
                'timestamp': timestamp,
                'action': data['action'].upper(),
                'device_id': data['device_id'],
                'vendor': data.get('vendor', 'Unknown'),
                'product': data.get('product', 'Unknown'),
                'raw_line': line
            }
        
        # Try Windows event log format
        match = self.WINDOWS_USB_PATTERN.match(line)
        if match:
            data = match.groupdict()
            
            # Detect USB action from message
            action = 'UNKNOWN'
            if 'connect' in data['message'].lower() or 'insert' in data['message'].lower():
                action = 'CONNECTED'
            elif 'disconnect' in data['message'].lower() or 'remov' in data['message'].lower():
                action = 'DISCONNECTED'
            
            return {
                'line_number': line_num,
                'timestamp': self._parse_windows_timestamp(data['timestamp']),
                'action': action,
                'device_id': self._extract_device_id(data['message']),
                'vendor': 'Unknown',
                'product': data['message'],
                'raw_line': line
            }
        
        # Fallback
        return {
            'line_number': line_num,
            'timestamp': None,
            'action': 'UNKNOWN',
            'device_id': 'unknown',
            'vendor': 'Unknown',
            'product': line,
            'raw_line': line
        }
    
    def _parse_windows_timestamp(self, ts_str: str) -> datetime:
        """Parse Windows event log timestamp"""
        try:
            return datetime.strptime(ts_str, '%m/%d/%Y %I:%M:%S %p')
        except:
            return None
    
    def _extract_device_id(self, message: str) -> str:
        """Extract device ID from message"""
        # Look for patterns like VID_XXXX&PID_XXXX
        match = re.search(r'(VID_[0-9A-F]{4}&PID_[0-9A-F]{4})', message, re.IGNORECASE)
        if match:
            return match.group(1)
        
        # Look for generic device identifiers
        match = re.search(r'Device\s+(\S+)', message, re.IGNORECASE)
        if match:
            return match.group(1)
        
        return 'unknown'


class NetworkLogAnalyzer(LogAnalyzer):
    """Analyzer for network/firewall logs"""
    
    # Network log patterns
    FIREWALL_PATTERN = re.compile(
        r'(?P<timestamp>\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2})\s+'
        r'(?P<action>ACCEPT|DENY|DROP|REJECT)\s+'
        r'(?P<protocol>TCP|UDP|ICMP)\s+'
        r'(?P<src_ip>\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}):(?P<src_port>\d+)\s*->\s*'
        r'(?P<dst_ip>\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}):(?P<dst_port>\d+)',
        re.IGNORECASE
    )
    
    IPTABLES_PATTERN = re.compile(
        r'(?P<month>\w{3})\s+(?P<day>\d{1,2})\s+(?P<time>\d{2}:\d{2}:\d{2})\s+'
        r'.*IN=(?P<in_iface>\S*)\s+OUT=(?P<out_iface>\S*)\s+'
        r'.*SRC=(?P<src_ip>\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})\s+'
        r'DST=(?P<dst_ip>\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})\s+'
        r'.*PROTO=(?P<protocol>\w+)\s+'
        r'(?:SPT=(?P<src_port>\d+)\s+)?'
        r'(?:DPT=(?P<dst_port>\d+))?',
        re.IGNORECASE
    )
    
    def parse_file(self, filepath: str) -> List[Dict[str, Any]]:
        """Parse network log file"""
        self.parsed_logs = []
        current_year = datetime.now().year
        
        try:
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                for line_num, line in enumerate(f, 1):
                    line = line.strip()
                    if not line:
                        continue
                    
                    parsed = self._parse_line(line, current_year, line_num)
                    if parsed:
                        self.parsed_logs.append(parsed)
        except Exception as e:
            print(f"Error parsing network log file: {e}")
        
        return self.parsed_logs
    
    def _parse_line(self, line: str, year: int, line_num: int) -> Dict[str, Any]:
        """Parse a single network log line"""
        
        # Try firewall format
        match = self.FIREWALL_PATTERN.match(line)
        if match:
            data = match.groupdict()
            
            try:
                timestamp = datetime.strptime(data['timestamp'], '%Y-%m-%d %H:%M:%S')
            except ValueError:
                timestamp = None
            
            return {
                'line_number': line_num,
                'timestamp': timestamp,
                'action': data['action'].upper(),
                'protocol': data['protocol'].upper(),
                'source_ip': data['src_ip'],
                'source_port': int(data['src_port']),
                'dest_ip': data['dst_ip'],
                'dest_port': int(data['dst_port']),
                'raw_line': line
            }
        
        # Try iptables format
        match = self.IPTABLES_PATTERN.match(line)
        if match:
            data = match.groupdict()
            timestamp_str = f"{year} {data['month']} {data['day']} {data['time']}"
            
            try:
                timestamp = datetime.strptime(timestamp_str, '%Y %b %d %H:%M:%S')
            except ValueError:
                timestamp = None
            
            return {
                'line_number': line_num,
                'timestamp': timestamp,
                'action': 'DROP',  # iptables logs are typically drops
                'protocol': data['protocol'].upper(),
                'source_ip': data['src_ip'],
                'source_port': int(data.get('src_port', 0)) if data.get('src_port') else None,
                'dest_ip': data['dst_ip'],
                'dest_port': int(data.get('dst_port', 0)) if data.get('dst_port') else None,
                'in_interface': data.get('in_iface'),
                'out_interface': data.get('out_iface'),
                'raw_line': line
            }
        
        # Fallback
        return {
            'line_number': line_num,
            'timestamp': None,
            'action': 'UNKNOWN',
            'protocol': 'UNKNOWN',
            'source_ip': 'unknown',
            'source_port': None,
            'dest_ip': 'unknown',
            'dest_port': None,
            'raw_line': line
        }


class LogDetector:
    """Automatically detect log type"""
    
    @staticmethod
    def detect_log_type(filepath: str) -> str:
        """
        Detect log type by analyzing file content
        Returns: 'syslog', 'usb', or 'network'
        """
        try:
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                # Read first few lines
                sample_lines = [f.readline() for _ in range(10)]
                content = '\n'.join(sample_lines).lower()
                
                # Check for USB-specific keywords
                usb_keywords = ['usb', 'device connected', 'device disconnected', 
                               'vid_', 'pid_', 'vendor', 'mass storage']
                if any(keyword in content for keyword in usb_keywords):
                    return 'usb'
                
                # Check for network-specific keywords
                network_keywords = ['firewall', 'iptables', 'src=', 'dst=', 
                                   'accept', 'deny', 'drop', 'proto=']
                if any(keyword in content for keyword in network_keywords):
                    return 'network'
                
                # Check for IP addresses (strong indicator of network logs)
                if re.search(r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}', content):
                    ip_count = len(re.findall(r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}', content))
                    if ip_count >= 3:  # Multiple IPs suggest network log
                        return 'network'
                
                # Default to syslog
                return 'syslog'
        
        except Exception as e:
            print(f"Error detecting log type: {e}")
            return 'syslog'


def analyze_log_file(filepath: str, log_type: str = None) -> tuple:
    """
    Analyze a log file and return parsed data
    Returns: (log_type, parsed_logs, dataframe)
    """
    
    # Auto-detect if not specified
    if log_type is None:
        log_type = LogDetector.detect_log_type(filepath)
    
    # Select appropriate analyzer
    if log_type == 'syslog':
        analyzer = SyslogAnalyzer()
    elif log_type == 'usb':
        analyzer = USBLogAnalyzer()
    elif log_type == 'network':
        analyzer = NetworkLogAnalyzer()
    else:
        analyzer = SyslogAnalyzer()  # Default
    
    # Parse the file
    parsed_logs = analyzer.parse_file(filepath)
    df = analyzer.to_dataframe()
    
    return log_type, parsed_logs, df
