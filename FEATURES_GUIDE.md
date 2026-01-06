# 🚀 Advanced Features Guide

## Overview
This guide covers the advanced features added to the Universal Log Analyzer to make it a comprehensive and professional log analysis tool.

---

## 📄 PDF Report Generation

### What It Does
Generates professional PDF reports containing log statistics, visualizations, and security alerts.

### How to Use
1. Navigate to **Dashboard** or **Export** page
2. Select a log file
3. Click **Export** → **PDF Report**
4. Download the generated PDF

### Report Contents
- **Summary Section**: Log file details, type, total entries, date range
- **Statistics**: Key metrics (total logs, errors, warnings, top services/IPs)
- **Alerts Section**: All security alerts with severity levels
- **Sample Logs**: Recent log entries
- **Professional Formatting**: Tables, colors, page numbers

### Use Cases
- Audit reports
- Security incident documentation
- Management presentations
- Compliance documentation

---

## 🛡️ Security Alerts System

### What It Does
Automatically detects suspicious activities and security events in your logs.

### Alert Types

#### Syslog Alerts
- **Failed Login Attempts** (HIGH)
  - Detects: `Failed password`, `authentication failure`
  - Example: Multiple SSH login failures
  
- **Critical System Errors** (CRITICAL)
  - Detects: `kernel panic`, `segmentation fault`, `fatal error`
  - Example: Application crashes
  
- **Out of Memory** (HIGH)
  - Detects: OOM killer events
  - Example: System running out of RAM
  
- **Service Failures** (MEDIUM)
  - Detects: Service start/stop failures
  - Example: Apache failed to start

#### USB Alerts
- **Unknown USB Device** (HIGH)
  - Detects: Unrecognized devices
  - Example: Unauthorized USB drive
  
- **Rapid USB Activity** (MEDIUM)
  - Detects: 10+ connections in 60 seconds
  - Example: Potential data exfiltration

#### Network Alerts
- **Port Scan Detection** (HIGH)
  - Detects: 10+ unique ports from same IP
  - Example: Network reconnaissance
  
- **Suspicious Port Access** (MEDIUM)
  - Detects: Access to ports 22, 23, 3389, 445
  - Example: SSH/RDP access attempts
  
- **Repeated Blocked Attempts** (HIGH)
  - Detects: 5+ blocked connections from same IP
  - Example: Brute force attack
  
- **External IP Access** (LOW)
  - Detects: Traffic from outside local network
  - Example: Internet connections

### Accessing Alerts
1. Click **Alerts** in navigation menu
2. View alert statistics:
   - Total alerts
   - Critical alerts
   - High severity alerts
   - Medium severity alerts
3. See alert type distribution
4. Review recent alerts table
5. Read explanations and recommended actions

### Alert Severity Levels
- 🔴 **CRITICAL**: Immediate action required
- 🟠 **HIGH**: Investigate soon
- 🟡 **MEDIUM**: Review when possible
- 🟢 **LOW**: Informational

---

## 📺 Real-Time Log Monitoring

### What It Does
Displays live log stream with automatic updates, similar to `tail -f` command.

### Features
- Auto-refresh (configurable: 2s, 5s, 10s, 30s)
- Terminal-style display with color-coded entries
- Live alert notifications
- Start/Stop controls
- Log count tracking
- File switching

### How to Use
1. Click **Monitor** in navigation menu
2. Select log file from dropdown
3. Configure settings:
   - **Refresh Interval**: How often to update (default: 5 seconds)
   - **Lines to Display**: Number of recent logs (default: 20)
4. Click **Start Monitoring**
5. Watch logs stream in real-time
6. Alerts appear at the top as they're detected

### Display Colors
- **Timestamps**: Blue
- **ERROR/CRITICAL**: Red
- **WARNING**: Yellow
- **INFO**: Cyan
- **ACCEPT**: Green
- **DENY/DROP**: Red

### Controls
- **Start Monitoring**: Begin live updates
- **Stop**: Pause updates
- **Clear**: Clear the display
- **File Selector**: Switch between log files

### Use Cases
- Server monitoring
- Debugging applications
- Security monitoring
- Real-time troubleshooting

---

## 🌙 Dark Mode

### What It Does
Provides an eye-friendly dark theme for the entire application.

### How to Use
1. Click the **moon icon** (🌙) in the top-right navigation bar
2. Theme switches to dark mode
3. Click **sun icon** (☀️) to return to light mode

### Features
- **Automatic Persistence**: Your preference is saved in browser
- **Smooth Transitions**: Theme changes smoothly
- **Full Coverage**: All pages support dark mode
- **Optimized Colors**: Carefully chosen for readability

### Theme Details

#### Light Mode (Default)
- Background: Light gray (#f8f9fa)
- Cards: White
- Text: Dark gray

#### Dark Mode
- Background: Dark gray (#1a1a1a)
- Cards: Charcoal (#2d2d2d)
- Text: Light gray (#e0e0e0)

### Use Cases
- Night-time usage
- Reduced eye strain
- Battery saving (OLED screens)
- Professional presentations

---

## 📊 Export Options

### Available Formats

#### 1. CSV Export
- Comma-separated values
- Compatible with Excel, Google Sheets
- Best for: Data analysis, spreadsheet imports

#### 2. JSON Export
- JavaScript Object Notation
- Structured data format
- Best for: API integration, programmatic processing

#### 3. Excel Export
- Native .xlsx format
- Preserves formatting
- Best for: Business reports, sharing with non-technical users

#### 4. PDF Report (NEW)
- Professional document
- Includes statistics and alerts
- Best for: Presentations, documentation, audits

### How to Export
1. Go to **Dashboard** or **Export** page
2. Select the log file
3. Click the desired export format
4. File downloads automatically

---

## 🎯 Tips for Best Results

### For Security Monitoring
1. Upload logs regularly
2. Check **Alerts** page daily
3. Use **Real-time Monitor** for live servers
4. Generate **PDF reports** for incidents

### For Analysis
1. Use **Dashboard** for quick insights
2. Apply filters to focus on specific events
3. Export to **Excel** for deeper analysis
4. Compare multiple log files

### For Presentations
1. Enable **Dark Mode** for professional look
2. Generate **PDF reports** with statistics
3. Show **Real-time Monitor** for live demos
4. Use **Dashboard** visualizations

### For Compliance
1. Generate **PDF reports** monthly
2. Archive **JSON exports** for records
3. Monitor **Critical alerts**
4. Document security events

---

## 🔧 Technical Details

### Alert Detection Engine
- Rule-based system
- Regex pattern matching
- Configurable thresholds
- Extensible architecture

### Real-time Monitoring
- AJAX polling (no WebSocket needed)
- Configurable refresh rates
- Efficient database queries
- Automatic alert integration

### PDF Generation
- ReportLab library
- Custom styling
- Table formatting
- Page numbering

### Dark Mode
- CSS custom properties
- LocalStorage persistence
- Smooth transitions
- Accessible colors

---

## 📚 Next Steps

1. **Explore**: Try each feature with sample logs
2. **Customize**: Adjust alert thresholds if needed
3. **Monitor**: Set up real-time monitoring for critical systems
4. **Report**: Generate PDF reports for documentation
5. **Share**: Export data in your preferred format

---

## 💡 FAQ

**Q: Can I add custom alert rules?**  
A: Yes, edit `app/alerts.py` to add new patterns.

**Q: How often does the monitor refresh?**  
A: Default is 5 seconds, configurable from 2-30 seconds.

**Q: Does dark mode work on mobile?**  
A: Yes, fully responsive on all devices.

**Q: What's the maximum log file size?**  
A: Depends on server memory, tested up to 100MB files.

**Q: Can I export filtered results?**  
A: Yes, apply filters in Dashboard, then export.

---

## 🆘 Troubleshooting

**Issue: Alerts not showing**  
- Check if alert rules match your log format
- Verify log type detection is correct

**Issue: Monitor not updating**  
- Check browser console for errors
- Verify file ID is correct
- Try different refresh interval

**Issue: PDF export fails**  
- Ensure reportlab is installed
- Check file permissions
- Verify log file has data

**Issue: Dark mode not persisting**  
- Check browser localStorage is enabled
- Clear browser cache and retry

---

**Need Help?** Check `DOCUMENTATION.md` for detailed API reference and technical documentation.
