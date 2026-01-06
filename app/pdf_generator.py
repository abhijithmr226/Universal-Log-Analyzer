"""
PDF Report Generator for Universal Log Analyzer
"""

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak, Image
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from datetime import datetime
import io
from typing import Dict, List, Any
import plotly.graph_objs as go
import os


class PDFReportGenerator:
    """Generate PDF reports for log analysis"""
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        """Setup custom paragraph styles"""
        # Title style
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#2c3e50'),
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        ))
        
        # Subtitle style
        self.styles.add(ParagraphStyle(
            name='CustomSubtitle',
            parent=self.styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#34495e'),
            spaceAfter=12,
            fontName='Helvetica-Bold'
        ))
        
        # Section header
        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=self.styles['Heading3'],
            fontSize=14,
            textColor=colors.HexColor('#2c3e50'),
            spaceAfter=10,
            spaceBefore=15,
            fontName='Helvetica-Bold'
        ))
    
    def generate_report(self, log_file_info: Dict, stats: Dict, 
                       alerts: List[Dict], log_type: str, 
                       sample_logs: List[Dict], output_path: str) -> str:
        """Generate comprehensive PDF report"""
        
        doc = SimpleDocTemplate(
            output_path,
            pagesize=letter,
            rightMargin=72,
            leftMargin=72,
            topMargin=72,
            bottomMargin=18,
        )
        
        story = []
        
        # Header
        story.extend(self._create_header(log_file_info))
        story.append(Spacer(1, 0.5*inch))
        
        # Executive Summary
        story.extend(self._create_summary(stats, log_type))
        story.append(Spacer(1, 0.3*inch))
        
        # Statistics Section
        story.extend(self._create_statistics(stats, log_type))
        story.append(Spacer(1, 0.3*inch))
        
        # Alerts Section
        if alerts:
            story.extend(self._create_alerts_section(alerts))
            story.append(Spacer(1, 0.3*inch))
        
        # Sample Logs
        story.extend(self._create_sample_logs(sample_logs, log_type))
        
        # Footer
        story.append(Spacer(1, 0.5*inch))
        story.extend(self._create_footer())
        
        # Build PDF
        doc.build(story)
        
        return output_path
    
    def _create_header(self, log_file_info: Dict) -> List:
        """Create report header"""
        elements = []
        
        # Title
        title = Paragraph("Universal Log Analyzer", self.styles['CustomTitle'])
        elements.append(title)
        
        # Subtitle
        subtitle = Paragraph("Log Analysis Report", self.styles['CustomSubtitle'])
        elements.append(subtitle)
        elements.append(Spacer(1, 0.2*inch))
        
        # File information table
        file_data = [
            ['Report Generated:', datetime.now().strftime('%Y-%m-%d %H:%M:%S')],
            ['Log File:', log_file_info.get('original_filename', 'N/A')],
            ['Log Type:', log_file_info.get('log_type', 'N/A').upper()],
            ['Upload Date:', log_file_info.get('uploaded_at', 'N/A')],
            ['Total Entries:', str(log_file_info.get('total_entries', 0))],
        ]
        
        file_table = Table(file_data, colWidths=[2*inch, 4*inch])
        file_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#ecf0f1')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ]))
        
        elements.append(file_table)
        
        return elements
    
    def _create_summary(self, stats: Dict, log_type: str) -> List:
        """Create executive summary"""
        elements = []
        
        elements.append(Paragraph("Executive Summary", self.styles['SectionHeader']))
        
        summary_text = f"""
        This report contains analysis of {stats.get('total_entries', 0)} log entries 
        from a {log_type.upper()} log file. The analysis period spans from 
        {stats.get('earliest_log', 'N/A')} to {stats.get('latest_log', 'N/A')}.
        """
        
        elements.append(Paragraph(summary_text, self.styles['BodyText']))
        
        return elements
    
    def _create_statistics(self, stats: Dict, log_type: str) -> List:
        """Create statistics section"""
        elements = []
        
        elements.append(Paragraph("Key Statistics", self.styles['SectionHeader']))
        
        if log_type == 'syslog':
            stat_data = [
                ['Metric', 'Value'],
                ['Total Entries', str(stats.get('total_entries', 0))],
                ['Critical Events', str(stats.get('critical_count', 0))],
                ['Error Events', str(stats.get('error_count', 0))],
                ['Warning Events', str(stats.get('warning_count', 0))],
                ['Unique Services', str(stats.get('unique_services', 0))],
                ['Top Service', stats.get('top_service', 'N/A')],
            ]
        elif log_type == 'usb':
            stat_data = [
                ['Metric', 'Value'],
                ['Total Entries', str(stats.get('total_entries', 0))],
                ['Unique Devices', str(stats.get('unique_devices', 0))],
                ['Connections', str(stats.get('connections', 0))],
                ['Disconnections', str(stats.get('disconnections', 0))],
            ]
        elif log_type == 'network':
            stat_data = [
                ['Metric', 'Value'],
                ['Total Entries', str(stats.get('total_entries', 0))],
                ['Unique Source IPs', str(stats.get('unique_source_ips', 0))],
                ['Unique Dest IPs', str(stats.get('unique_dest_ips', 0))],
                ['Blocked Connections', str(stats.get('blocked_count', 0))],
                ['Allowed Connections', str(stats.get('allowed_count', 0))],
                ['Top Protocol', stats.get('top_protocol', 'N/A')],
            ]
        else:
            stat_data = [['Metric', 'Value'], ['Total Entries', str(stats.get('total_entries', 0))]]
        
        stat_table = Table(stat_data, colWidths=[3*inch, 3*inch])
        stat_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#ecf0f1')]),
        ]))
        
        elements.append(stat_table)
        
        return elements
    
    def _create_alerts_section(self, alerts: List[Dict]) -> List:
        """Create alerts section"""
        elements = []
        
        elements.append(Paragraph("Security Alerts", self.styles['SectionHeader']))
        
        if not alerts:
            elements.append(Paragraph("No security alerts detected.", self.styles['BodyText']))
            return elements
        
        # Alert summary
        from collections import Counter
        severity_count = Counter(a['severity'] for a in alerts)
        
        summary_text = f"""
        <b>Total Alerts:</b> {len(alerts)}<br/>
        <b>Critical:</b> {severity_count.get('CRITICAL', 0)} | 
        <b>High:</b> {severity_count.get('HIGH', 0)} | 
        <b>Medium:</b> {severity_count.get('MEDIUM', 0)} | 
        <b>Low:</b> {severity_count.get('LOW', 0)}
        """
        elements.append(Paragraph(summary_text, self.styles['BodyText']))
        elements.append(Spacer(1, 0.2*inch))
        
        # Alert table
        alert_data = [['Severity', 'Type', 'Description', 'Timestamp']]
        
        for alert in alerts[:20]:  # Limit to top 20 alerts
            timestamp = alert.get('timestamp')
            if timestamp:
                ts_str = timestamp.strftime('%Y-%m-%d %H:%M:%S') if hasattr(timestamp, 'strftime') else str(timestamp)
            else:
                ts_str = 'N/A'
            
            alert_data.append([
                alert.get('severity', 'N/A'),
                alert.get('type', 'N/A'),
                alert.get('description', 'N/A')[:50],
                ts_str
            ])
        
        alert_table = Table(alert_data, colWidths=[1*inch, 1.5*inch, 2.5*inch, 1.5*inch])
        alert_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#e74c3c')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#fadbd8')]),
        ]))
        
        elements.append(alert_table)
        
        return elements
    
    def _create_sample_logs(self, sample_logs: List[Dict], log_type: str) -> List:
        """Create sample logs section"""
        elements = []
        
        elements.append(Paragraph("Sample Log Entries", self.styles['SectionHeader']))
        
        if not sample_logs:
            elements.append(Paragraph("No log entries available.", self.styles['BodyText']))
            return elements
        
        # Create table based on log type
        if log_type == 'syslog':
            headers = ['Timestamp', 'Severity', 'Service', 'Message']
            log_data = [headers]
            
            for log in sample_logs[:15]:
                timestamp = log.get('timestamp')
                ts_str = timestamp.strftime('%m-%d %H:%M:%S') if timestamp and hasattr(timestamp, 'strftime') else 'N/A'
                
                log_data.append([
                    ts_str,
                    log.get('severity', 'N/A')[:10],
                    log.get('service', 'N/A')[:15],
                    log.get('message', 'N/A')[:60]
                ])
            
            col_widths = [1.2*inch, 0.8*inch, 1*inch, 3.5*inch]
        
        elif log_type == 'usb':
            headers = ['Timestamp', 'Action', 'Device ID', 'Vendor']
            log_data = [headers]
            
            for log in sample_logs[:15]:
                timestamp = log.get('timestamp')
                ts_str = timestamp.strftime('%m-%d %H:%M:%S') if timestamp and hasattr(timestamp, 'strftime') else 'N/A'
                
                log_data.append([
                    ts_str,
                    log.get('action', 'N/A'),
                    log.get('device_id', 'N/A')[:20],
                    log.get('vendor', 'N/A')[:20]
                ])
            
            col_widths = [1.2*inch, 1*inch, 2*inch, 2.3*inch]
        
        elif log_type == 'network':
            headers = ['Timestamp', 'Action', 'Source IP', 'Dest IP', 'Protocol']
            log_data = [headers]
            
            for log in sample_logs[:15]:
                timestamp = log.get('timestamp')
                ts_str = timestamp.strftime('%m-%d %H:%M:%S') if timestamp and hasattr(timestamp, 'strftime') else 'N/A'
                
                log_data.append([
                    ts_str,
                    log.get('action', 'N/A'),
                    log.get('source_ip', 'N/A'),
                    log.get('dest_ip', 'N/A'),
                    log.get('protocol', 'N/A')
                ])
            
            col_widths = [1.2*inch, 0.8*inch, 1.5*inch, 1.5*inch, 1*inch]
        else:
            return elements
        
        log_table = Table(log_data, colWidths=col_widths)
        log_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#34495e')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 7),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
            ('TOPPADDING', (0, 0), (-1, -1), 5),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#ecf0f1')]),
        ]))
        
        elements.append(log_table)
        
        return elements
    
    def _create_footer(self) -> List:
        """Create report footer"""
        elements = []
        
        footer_text = f"""
        <para alignment="center">
        <font size="8" color="#7f8c8d">
        This report was automatically generated by Universal Log Analyzer<br/>
        Report Date: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}<br/>
        For questions or support, please refer to the application documentation.
        </font>
        </para>
        """
        
        elements.append(Paragraph(footer_text, self.styles['BodyText']))
        
        return elements
