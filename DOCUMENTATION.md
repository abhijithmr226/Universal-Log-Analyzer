# Universal Log Analyzer - Project Documentation

## Table of Contents
1. [Architecture Overview](#architecture-overview)
2. [Database Schema](#database-schema)
3. [Log Parsing Logic](#log-parsing-logic)
4. [API Reference](#api-reference)
5. [Customization Guide](#customization-guide)

## Architecture Overview

### Application Structure

```
┌─────────────────────────────────────────┐
│         User Interface (Browser)         │
│          Bootstrap 5 + Plotly.js         │
└─────────────────┬───────────────────────┘
                  │ HTTP Requests
┌─────────────────▼───────────────────────┐
│         Flask Routes (routes.py)         │
│  - Upload handling                       │
│  - Dashboard rendering                   │
│  - Search & filter                       │
│  - Export generation                     │
└─────────────────┬───────────────────────┘
                  │
        ┌─────────┴─────────┐
        │                   │
┌───────▼────────┐  ┌───────▼────────┐
│  Analyzers     │  │  Database      │
│  (analyzers.py)│  │  (SQLAlchemy)  │
│                │  │                │
│ - SyslogAnalyzer   │  - LogFile     │
│ - USBAnalyzer      │  - User        │
│ - NetworkAnalyzer  │  - ParsedLog   │
└────────────────┘  └────────────────┘
```

### Request Flow

1. **Upload**: User uploads file → Flask route → Save to uploads/ → Analyze → Save to DB
2. **Dashboard**: Request → Load file from DB → Parse with analyzer → Generate charts → Render
3. **Search**: AJAX request → Filter DataFrame → Return JSON → Update UI
4. **Export**: Request → Load file → Parse → Convert format → Send file

## Database Schema

### LogFile Table
```sql
CREATE TABLE log_file (
    id INTEGER PRIMARY KEY,
    filename VARCHAR(255) NOT NULL,
    original_filename VARCHAR(255) NOT NULL,
    log_type VARCHAR(50) NOT NULL,
    file_size INTEGER,
    uploaded_at DATETIME,
    user_id INTEGER,
    total_entries INTEGER,
    error_count INTEGER,
    warning_count INTEGER
);
```

### User Table (Optional - for authentication)
```sql
CREATE TABLE user (
    id INTEGER PRIMARY KEY,
    username VARCHAR(80) UNIQUE NOT NULL,
    email VARCHAR(120) UNIQUE NOT NULL,
    password_hash VARCHAR(128),
    created_at DATETIME,
    is_admin BOOLEAN
);
```

## Log Parsing Logic

### Syslog Parser

**Pattern**: 
```regex
(?P<month>\w{3})\s+(?P<day>\d{1,2})\s+(?P<time>\d{2}:\d{2}:\d{2})\s+
(?P<hostname>\S+)\s+(?P<service>\S+?)(?:\[(?P<pid>\d+)\])?:\s+
(?P<message>.*)
```

**Extracted Fields**:
- timestamp (constructed from month, day, time)
- hostname
- service
- PID (optional)
- message
- severity (detected from keywords)

**Severity Detection**:
- Keywords: error, critical, warning, info, debug
- Default: INFO

### USB Parser

**Pattern**:
```regex
(?P<timestamp>\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2})\s+
(?P<action>Connected|Disconnected|Removed|Inserted)\s+
(?:USB\s+)?Device\s+(?:ID\s+)?(?P<device_id>\S+)\s*
(?:Vendor:\s*(?P<vendor>[^,\n]+))?\s*
(?:Product:\s*(?P<product>[^\n]+))?
```

**Extracted Fields**:
- timestamp
- action (CONNECTED/DISCONNECTED)
- device_id (VID_XXXX&PID_XXXX)
- vendor
- product

### Network Parser

**Pattern**:
```regex
(?P<timestamp>\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2})\s+
(?P<action>ACCEPT|DENY|DROP|REJECT)\s+
(?P<protocol>TCP|UDP|ICMP)\s+
(?P<src_ip>\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}):(?P<src_port>\d+)\s*->\s*
(?P<dst_ip>\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}):(?P<dst_port>\d+)
```

**Extracted Fields**:
- timestamp
- action (ACCEPT/DENY/DROP/REJECT)
- protocol (TCP/UDP/ICMP)
- source_ip, source_port
- dest_ip, dest_port

## API Reference

### GET /
**Description**: Home page with statistics

**Response**: HTML page with:
- Total uploaded files
- Recent uploads
- Log type distribution

### POST /upload
**Description**: Upload and analyze log file

**Parameters**:
- `file`: File upload (multipart/form-data)
- `log_type`: "auto" | "syslog" | "usb" | "network"

**Response**: Redirect to dashboard

### GET /dashboard/<file_id>
**Description**: View analytics dashboard

**Response**: HTML page with:
- Statistics cards
- Plotly charts
- Log entries table

### POST /search
**Description**: Search and filter logs

**Parameters**:
- `file_id`: Log file ID
- `query`: Search text
- `log_level`: Severity filter (syslog only)
- `start_date`: Start date (YYYY-MM-DD)
- `end_date`: End date (YYYY-MM-DD)

**Response**: JSON
```json
{
  "total": 150,
  "logs": [
    {
      "timestamp": "2026-01-05 10:23:15",
      "severity": "INFO",
      "message": "...",
      ...
    }
  ]
}
```

### GET /export/<file_id>/<format>
**Description**: Download exported logs

**Formats**: csv | json | excel

**Response**: File download

## Customization Guide

### Adding a New Log Type

1. **Create Analyzer Class** in `analyzers.py`:
```python
class CustomLogAnalyzer(LogAnalyzer):
    PATTERN = re.compile(r'your_regex_pattern')
    
    def parse_file(self, filepath: str):
        # Implementation
        pass
```

2. **Update LogDetector**:
```python
def detect_log_type(filepath: str):
    # Add detection logic
    if 'custom_keyword' in content:
        return 'custom'
```

3. **Update Routes** in `routes.py`:
```python
if log_type == 'custom':
    analyzer = CustomLogAnalyzer()
```

4. **Add Template Support** in `dashboard.html`:
```html
{% elif log_type == 'custom' %}
    <!-- Custom log table columns -->
{% endif %}
```

### Customizing Charts

Edit `generate_charts()` in `routes.py`:

```python
# Add new chart
fig = go.Figure(data=[...])
fig.update_layout(title='Your Chart Title')
charts['your_chart'] = json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)
```

### Changing Upload Limits

Edit `config.py`:
```python
MAX_CONTENT_LENGTH = 32 * 1024 * 1024  # 32MB
ALLOWED_EXTENSIONS = {'log', 'txt', 'csv', 'json'}
```

### Adding Authentication

Uncomment and configure in `app/__init__.py`:

```python
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))
```

Create login routes in `routes.py`:
```python
@main.route('/login', methods=['GET', 'POST'])
def login():
    # Implementation
```

## Performance Optimization

### For Large Files

1. **Streaming Parse**:
```python
def parse_file_streaming(filepath):
    with open(filepath, 'r') as f:
        for chunk in pd.read_csv(f, chunksize=1000):
            yield chunk
```

2. **Limit Session Storage**:
```python
session['parsed_logs'] = parsed_logs[:500]  # Reduce limit
```

3. **Add Pagination**:
```python
page = request.args.get('page', 1, type=int)
logs = parsed_logs[(page-1)*100:page*100]
```

### Database Indexing

Add indexes for faster queries:
```python
class LogFile(db.Model):
    # Add indexes
    __table_args__ = (
        db.Index('idx_log_type', 'log_type'),
        db.Index('idx_uploaded_at', 'uploaded_at'),
    )
```

## Testing

### Manual Testing Checklist

- [ ] Upload syslog file
- [ ] Upload USB log file
- [ ] Upload network log file
- [ ] Test auto-detection
- [ ] Search functionality
- [ ] Date range filter
- [ ] CSV export
- [ ] JSON export
- [ ] Excel export
- [ ] Delete file
- [ ] Large file (>5MB)

### Unit Tests (Future Enhancement)

Create `tests/test_analyzers.py`:
```python
import unittest
from app.analyzers import SyslogAnalyzer

class TestSyslogAnalyzer(unittest.TestCase):
    def test_parse_line(self):
        analyzer = SyslogAnalyzer()
        # Test cases
```

## Deployment

### Development
```bash
python run.py
```

### Production with Gunicorn
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 run:app
```

### Docker Deployment
Create `Dockerfile`:
```dockerfile
FROM python:3.9
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "run:app"]
```

## Security Best Practices

1. **Change SECRET_KEY** in production
2. **Use environment variables** for sensitive data
3. **Enable HTTPS** in production
4. **Implement rate limiting** for uploads
5. **Add CSRF protection** (Flask-WTF)
6. **Sanitize file uploads** (already implemented)
7. **Use prepared statements** for database (SQLAlchemy does this)

## Troubleshooting Guide

### Common Issues

1. **Import Error**: Activate venv and install requirements
2. **Database Locked**: Close other connections or restart
3. **Chart Not Showing**: Check browser console for errors
4. **Upload Failed**: Check file size and extension
5. **Parse Error**: Verify log format matches patterns

---

**For more information, see [README.md](README.md) and [QUICKSTART.md](QUICKSTART.md)**
