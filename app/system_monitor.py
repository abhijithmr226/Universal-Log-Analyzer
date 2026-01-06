"""
Real-Time System Monitoring Module
Monitors CPU, Memory, Disk, Network, and Processes
"""

import psutil
import platform
from datetime import datetime
import json

class SystemMonitor:
    """Real-time system monitoring"""
    
    def __init__(self):
        """Initialize system monitor"""
        self.platform = platform.system()
        self.hostname = platform.node()
    
    def get_cpu_info(self):
        """Get CPU usage and information"""
        try:
            cpu_percent = psutil.cpu_percent(interval=1, percpu=False)
            cpu_count = psutil.cpu_count()
            cpu_freq = psutil.cpu_freq()
            
            return {
                'usage_percent': round(cpu_percent, 2),
                'cores': cpu_count,
                'frequency_mhz': round(cpu_freq.current, 2) if cpu_freq else 0,
                'status': 'critical' if cpu_percent > 90 else 'warning' if cpu_percent > 70 else 'normal'
            }
        except Exception as e:
            return {'error': str(e), 'usage_percent': 0}
    
    def get_memory_info(self):
        """Get memory usage"""
        try:
            memory = psutil.virtual_memory()
            swap = psutil.swap_memory()
            
            return {
                'total_gb': round(memory.total / (1024**3), 2),
                'available_gb': round(memory.available / (1024**3), 2),
                'used_gb': round(memory.used / (1024**3), 2),
                'percent': round(memory.percent, 2),
                'swap_percent': round(swap.percent, 2),
                'status': 'critical' if memory.percent > 90 else 'warning' if memory.percent > 75 else 'normal'
            }
        except Exception as e:
            return {'error': str(e), 'percent': 0}
    
    def get_disk_info(self):
        """Get disk usage"""
        try:
            disks = []
            for partition in psutil.disk_partitions():
                try:
                    usage = psutil.disk_usage(partition.mountpoint)
                    disks.append({
                        'device': partition.device,
                        'mountpoint': partition.mountpoint,
                        'total_gb': round(usage.total / (1024**3), 2),
                        'used_gb': round(usage.used / (1024**3), 2),
                        'free_gb': round(usage.free / (1024**3), 2),
                        'percent': round(usage.percent, 2),
                        'status': 'critical' if usage.percent > 90 else 'warning' if usage.percent > 80 else 'normal'
                    })
                except PermissionError:
                    continue
            return disks
        except Exception as e:
            return [{'error': str(e)}]
    
    def get_network_info(self):
        """Get network statistics"""
        try:
            net_io = psutil.net_io_counters()
            connections = len(psutil.net_connections())
            
            return {
                'bytes_sent_mb': round(net_io.bytes_sent / (1024**2), 2),
                'bytes_recv_mb': round(net_io.bytes_recv / (1024**2), 2),
                'packets_sent': net_io.packets_sent,
                'packets_recv': net_io.packets_recv,
                'connections': connections,
                'errors_in': net_io.errin,
                'errors_out': net_io.errout
            }
        except Exception as e:
            return {'error': str(e)}
    
    def get_process_info(self, limit=10):
        """Get top processes by CPU and Memory"""
        try:
            processes = []
            for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent', 'status']):
                try:
                    pinfo = proc.info
                    processes.append({
                        'pid': pinfo['pid'],
                        'name': pinfo['name'],
                        'cpu_percent': round(pinfo['cpu_percent'] or 0, 2),
                        'memory_percent': round(pinfo['memory_percent'] or 0, 2),
                        'status': pinfo['status']
                    })
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
            
            # Sort by CPU usage
            top_by_cpu = sorted(processes, key=lambda x: x['cpu_percent'], reverse=True)[:limit]
            # Sort by Memory usage
            top_by_mem = sorted(processes, key=lambda x: x['memory_percent'], reverse=True)[:limit]
            
            return {
                'top_cpu': top_by_cpu,
                'top_memory': top_by_mem,
                'total_processes': len(processes)
            }
        except Exception as e:
            return {'error': str(e), 'top_cpu': [], 'top_memory': []}
    
    def get_system_info(self):
        """Get general system information"""
        try:
            boot_time = datetime.fromtimestamp(psutil.boot_time())
            uptime_seconds = (datetime.now() - boot_time).total_seconds()
            
            return {
                'hostname': self.hostname,
                'platform': self.platform,
                'platform_version': platform.version(),
                'architecture': platform.machine(),
                'processor': platform.processor(),
                'boot_time': boot_time.strftime('%Y-%m-%d %H:%M:%S'),
                'uptime_hours': round(uptime_seconds / 3600, 2)
            }
        except Exception as e:
            return {'error': str(e)}
    
    def get_alerts(self):
        """Check for system alerts"""
        alerts = []
        
        try:
            # CPU alerts
            cpu = self.get_cpu_info()
            if cpu.get('usage_percent', 0) > 90:
                alerts.append({
                    'type': 'CPU',
                    'severity': 'CRITICAL',
                    'message': f"CPU usage is critically high: {cpu['usage_percent']}%"
                })
            elif cpu.get('usage_percent', 0) > 70:
                alerts.append({
                    'type': 'CPU',
                    'severity': 'WARNING',
                    'message': f"CPU usage is high: {cpu['usage_percent']}%"
                })
            
            # Memory alerts
            memory = self.get_memory_info()
            if memory.get('percent', 0) > 90:
                alerts.append({
                    'type': 'Memory',
                    'severity': 'CRITICAL',
                    'message': f"Memory usage is critically high: {memory['percent']}%"
                })
            elif memory.get('percent', 0) > 75:
                alerts.append({
                    'type': 'Memory',
                    'severity': 'WARNING',
                    'message': f"Memory usage is high: {memory['percent']}%"
                })
            
            # Disk alerts
            disks = self.get_disk_info()
            for disk in disks:
                if disk.get('percent', 0) > 90:
                    alerts.append({
                        'type': 'Disk',
                        'severity': 'CRITICAL',
                        'message': f"Disk {disk['mountpoint']} is critically full: {disk['percent']}%"
                    })
                elif disk.get('percent', 0) > 80:
                    alerts.append({
                        'type': 'Disk',
                        'severity': 'WARNING',
                        'message': f"Disk {disk['mountpoint']} is getting full: {disk['percent']}%"
                    })
        
        except Exception as e:
            alerts.append({
                'type': 'System',
                'severity': 'ERROR',
                'message': f"Error checking system alerts: {str(e)}"
            })
        
        return alerts
    
    def get_full_snapshot(self):
        """Get complete system snapshot"""
        return {
            'timestamp': datetime.now().isoformat(),
            'system': self.get_system_info(),
            'cpu': self.get_cpu_info(),
            'memory': self.get_memory_info(),
            'disk': self.get_disk_info(),
            'network': self.get_network_info(),
            'processes': self.get_process_info(),
            'alerts': self.get_alerts()
        }
