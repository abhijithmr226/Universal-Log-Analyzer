# 🚀 Universal Log Analyzer

<div align="center">

**A powerful Flask-based web application for analyzing system logs with enterprise-grade features**

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg?style=for-the-badge&logo=python)
![Flask](https://img.shields.io/badge/Flask-3.0.0-green.svg?style=for-the-badge&logo=flask)
![Bootstrap](https://img.shields.io/badge/Bootstrap-5.3-purple.svg?style=for-the-badge&logo=bootstrap)
![Elasticsearch](https://img.shields.io/badge/Elasticsearch-8.11-yellow.svg?style=for-the-badge&logo=elasticsearch)
![Docker](https://img.shields.io/badge/Docker-Ready-blue.svg?style=for-the-badge&logo=docker)
![License](https://img.shields.io/badge/License-MIT-green.svg?style=for-the-badge)

<br />

### Quick Links
[📖 Documentation](DOCUMENTATION.md) • [🚀 Quick Start](QUICKSTART.md) • [📋 Features](FEATURES_GUIDE.md) • [🐛 Issues](https://github.com) • [💬 Discussions](https://github.com)

<br/>

</div>

---

## 🎯 Overview

Universal Log Analyzer is a **comprehensive enterprise-grade web application** for analyzing system logs, USB event logs, and network/firewall logs. It features **Elasticsearch integration**, **automatic monitoring**, **PDF report generation**, and **production-ready deployment options** for advanced log management and security analytics.

Perfect for system administrators, security analysts, and DevOps teams who need to parse, visualize, and export logs across multiple formats.

---

## ✨ Core Features

### 🔍 **Multi-Format Log Support**
```
✅ Syslog (Standard, BSD, Linux)     ✅ USB Logs (Device events)
✅ Network Logs (Firewall, iptables) ✅ Auto-Detection (Smart parsing)
```

### 📊 **Analytics & Visualization**
| Feature | Details |
|---------|---------|
| 📈 Interactive Charts | Plotly.js visualizations |
| 🔎 Advanced Search | Filter by date, severity, IP, device ID |
| 📊 Real-time Stats | Event counts, trends, severity distribution |
| 🎯 Smart Detection | Auto-identifies log format and structure |

### 🛡️ **Security & Monitoring**
- ✅ **Failed Login Detection** - Identifies unauthorized access attempts
- ✅ **Critical Error Alerts** - Automatic system error identification
- ✅ **USB Security** - Unknown device connection alerts
- ✅ **Port Scan Detection** - Network threat identification
- ✅ **Real-time Monitoring** - Live log stream with auto-refresh
- ✅ **Alert Dashboard** - Centralized security event view

### 📥 **Export & Reporting**
```
CSV Format      │ JSON Format    │ Excel (.xlsx)  │ PDF Reports
Spreadsheets    │ APIs & Tools   │ Advanced Calc  │ Professional
```

### 🏢 **Enterprise-Ready**
- 🔍 **Elasticsearch Integration** - Scalable log storage and search
- 🔄 **Logstash Pipeline** - Automated log processing
- 📦 **Docker Support** - Containerized deployment
- ☸️ **Kubernetes Ready** - Production K8s manifests
- 👁️ **File Watching** - Automatic log file detection
- 🌐 **Filebeat Integration** - Log shipping support

---

## 🏗️ Architecture & Structure

```
📁 Log-Analyzer/
├── 🎨 app/                          # Flask Application
│   ├── 📄 __init__.py               # App Factory
│   ├── 🛣️  routes.py                # Web Routes & Controllers
│   ├── 🔍 analyzers.py              # Log Parsing Engine
│   ├── 📊 models.py                 # Database Models
│   ├── ⚠️  alerts.py                # Alert Detection System
│   ├── 📑 pdf_generator.py          # PDF Report Generator
│   ├── 🔌 elasticsearch_client.py   # ES Integration
│   ├── 👁️  log_watcher.py           # File Monitoring
│   ├── 📁 static/
│   │   └── 📝 sample_logs/          # Sample Files (for testing)
│   └── 📁 templates/
│       ├── 🏠 index.html            # Home Dashboard
│       ├── 📤 upload.html           # Upload Interface
│       ├── 📊 dashboard.html        # Analytics Dashboard
│       ├── ⚠️  alerts.html          # Security Alerts
│       └── 📁 ...
├── ☸️  kubernetes/                  # K8s Manifests
│   ├── deployment.yaml
│   ├── elasticsearch.yaml
│   └── logstash.yaml
├── 🔄 logstash/                     # Logstash Config
├── 🐙 filebeat/                     # Filebeat Config
├── 🐳 Dockerfile                    # Docker Image
├── 🎯 config.py                     # Configuration
├── 📋 requirements.txt               # Dependencies
└── 🚀 run.py                        # Entry Point
```

---

## 🚀 Quick Start (5 Minutes)

### 1️⃣ Prerequisites
```bash
# Required
- Python 3.8+
- pip package manager
- Virtual environment (recommended)
```

### 2️⃣ Installation

**Windows:**
```powershell
# Clone or download
cd Log-Analyzer

# Create virtual environment
python -m venv venv
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run the app
python run.py
```

**Linux/macOS:**
```bash
cd Log-Analyzer
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python run.py
```

### 3️⃣ Access Application
```
🌐 http://localhost:5000
```

### 4️⃣ First Steps
1. Go to **Upload** page
2. Upload a sample log file (or download from app)
3. View **Dashboard** for analytics
4. Explore **Alerts** for security events
5. **Export** data in your preferred format

---

## 📖 Detailed Usage Guide

### 📤 Uploading Logs

```
1. Click "Upload" in navigation
2. Drag & drop or select file (.log, .txt, .csv)
3. Auto-detect or manually select log type
4. Click "Upload & Analyze"
```

**Supported Formats:**
- Syslog files
- USB device logs
- Network/firewall logs
- Custom formats (via regex)

### 📊 Viewing Analytics

The **Dashboard** provides:
- 📈 Total entries count
- ⚠️ Error/warning counts
- 📉 Trend charts over time
- 🥧 Severity distribution
- 🔝 Top services/devices
- 📋 Detailed log table

### 🔎 Search & Filter

```
Filter by:
├── 🔤 Text search
├── 📅 Date range
├── ⚠️  Severity level
├── 🏠 Hostname
├── 🖥️  Service/Application
├── 🌐 IP Address
└── 🔌 Port Number
```

### ⚠️ Security Alerts

Automatic detection of:
- ❌ Failed login attempts
- 🔴 Critical system errors
- 🚨 Unknown USB devices
- 🎯 Port scan activity
- 🔗 Suspicious traffic patterns

### 💾 Export Data

**Available Formats:**
```
┌─────────────┬──────────────────────────────┐
│   Format    │         Best For              │
├─────────────┼──────────────────────────────┤
│ CSV         │ Excel, Google Sheets         │
│ JSON        │ APIs, Programming            │
│ Excel       │ Advanced analysis            │
│ PDF         │ Reports, sharing             │
└─────────────┴──────────────────────────────┘
```

---

## ⚙️ Configuration

Edit `config.py` to customize:

```python
# 📤 Upload Settings
MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max
ALLOWED_EXTENSIONS = {'log', 'txt', 'csv'}

# 📊 Display Settings
LOGS_PER_PAGE = 100

# 🗄️ Database
SQLALCHEMY_DATABASE_URI = 'sqlite:///logs.db'

# ⏰ Log Retention
LOG_RETENTION_DAYS = 30
```

---

## 🐳 Docker Deployment

### Single Container
```bash
docker build -t log-analyzer .
docker run -p 5000:5000 log-analyzer
```

### Full ELK Stack
```bash
docker-compose up -d
# Includes: Flask + Elasticsearch + Logstash + Kibana
```

Access services:
- Flask App: `http://localhost:5000`
- Kibana: `http://localhost:5601`
- Elasticsearch: `http://localhost:9200`

---

## ☸️ Kubernetes Deployment

```bash
# Deploy to K8s cluster
kubectl apply -f kubernetes/

# Check status
kubectl get pods -n log-analyzer
```

Resources created:
- Namespace
- Flask deployment
- Elasticsearch deployment
- Logstash deployment
- Services & ConfigMaps

---

## 🛠️ Technology Stack

### Backend
```
Flask 3.0.0          Web Framework
SQLAlchemy           Database ORM
Pandas               Data Processing
Plotly               Charting
Werkzeug             WSGI Utilities
```

### Frontend
```
Bootstrap 5.3        UI Framework
Plotly.js            Interactive Charts
HTML5/CSS3           Markup & Styling
Vanilla JavaScript   Interactivity
```

### Data Processing
```
Python Regex         Log Parsing
Pandas               DataFrame Operations
openpyxl             Excel Generation
ReportLab            PDF Generation
```

### Enterprise
```
Elasticsearch        Log Storage
Logstash             Log Processing
Filebeat             Log Shipping
Kibana               Visualization
Docker               Containerization
Kubernetes           Orchestration
```

---

## 📝 Log Format Examples

### Syslog
```
Jan  5 10:23:15 webserver01 sshd[12345]: Accepted publickey for admin from 192.168.1.100
Sep 23 12:45:01 localhost kernel: Out of memory: Kill process 1234 (apache2)
```

### USB Logs
```
2026-01-05 09:15:23 Connected USB Device VID_0781&PID_5567 Vendor: SanDisk Product: Cruzer
2026-01-05 09:20:45 Disconnected USB Device Serial: 1A2B3C4D5E6F7G8H
```

### Network Logs
```
2026-01-05 08:00:15 ACCEPT TCP 192.168.1.100:52341->10.0.0.10:22
2026-01-05 08:01:22 DROP UDP 203.0.113.45:53->192.168.1.0/24:53 (Port Scan)
```

---

## 🔒 Security Features

```
✅ File Type Validation   - Only .log, .txt, .csv allowed
✅ Size Limits           - Maximum 16MB per upload
✅ Secure Filenames      - Sanitized with werkzeug
✅ Input Sanitization    - XSS & injection protection
✅ Session Management    - Secure session handling
✅ CORS Protection       - Cross-origin safeguards
```

---

## 🎓 Learning Outcomes

This project demonstrates:

```
✅ Full-Stack Web Development
✅ Regular Expression Mastery
✅ Data Visualization Techniques
✅ Database Design & ORM
✅ RESTful API Design
✅ Responsive Web Design
✅ Security Best Practices
✅ File Handling & Processing
✅ Docker & Container Basics
✅ Cloud Deployment (K8s)
```

---

## 📊 Sample Logs

Test files included in `app/static/sample_logs/`:

```
📄 sample_syslog.log     - System log examples
📄 sample_usb.log        - USB device events
📄 sample_network.log    - Network/firewall logs
```

Download directly from Upload page or use your own.

---

## 🐛 Troubleshooting

### 🔴 Import Errors
```bash
pip install --upgrade -r requirements.txt
pip install --upgrade pip setuptools wheel
```

### 🔴 Database Issues
```bash
# Delete old database and let app recreate it
del logs.db
python run.py
```

### 🔴 Port Already in Use
Edit `run.py`:
```python
app.run(debug=True, port=5001)  # Use different port
```

### 🔴 Memory Issues
Reduce `MAX_CONTENT_LENGTH` in `config.py`:
```python
MAX_CONTENT_LENGTH = 8 * 1024 * 1024  # 8MB instead of 16MB
```

---

## 📚 API Reference

### REST Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| **GET** | `/` | Home page & statistics |
| **GET/POST** | `/upload` | Upload interface & handler |
| **GET** | `/dashboard/<id>` | Analytics dashboard |
| **POST** | `/search` | Search & filter logs |
| **GET** | `/alerts` | Security alerts view |
| **GET** | `/export/<id>/<fmt>` | Download export (csv/json/xlsx/pdf) |
| **POST** | `/delete/<id>` | Delete log file |
| **GET** | `/api/stats/<id>` | Statistics JSON |

---

## 🤝 Contributing

Contributions are welcome! 

```
1. Fork the repository
2. Create feature branch (git checkout -b feature/amazing-feature)
3. Commit changes (git commit -m 'Add amazing feature')
4. Push to branch (git push origin feature/amazing-feature)
5. Open Pull Request
```

---

## 📄 License

This project is open-source under the **MIT License**.

See [LICENSE](LICENSE) for details.

---

## 👨‍💻 Author & Credits

**Universal Log Analyzer**  
Final Year Project - 2026

Built with ❤️ using:
- Flask - Web Framework
- Bootstrap - UI Design
- Plotly - Visualizations
- Elasticsearch - Log Storage

---

## 🎯 Roadmap & Future Enhancements

### 🔄 Planned Features
- [ ] WebSocket-based real-time monitoring
- [ ] User authentication & multi-tenant support
- [ ] Machine learning anomaly detection
- [ ] Batch multi-file processing
- [ ] Custom regex pattern builder
- [ ] Email alerts integration
- [ ] LDAP/Active Directory auth
- [ ] Advanced log correlation
- [ ] Custom dashboards

### 🐛 Known Limitations
- Maximum 16MB file upload
- SQLite for small-medium deployments
- Single-server by default (clustering via K8s)

---

## 📞 Support & Feedback

### Getting Help
- 📖 Check [DOCUMENTATION.md](DOCUMENTATION.md)
- 🚀 Review [QUICKSTART.md](QUICKSTART.md)
- 📋 See [FEATURES_GUIDE.md](FEATURES_GUIDE.md)
- 🔍 Search existing [GitHub Issues](https://github.com)

### Report Issues
- 🐛 [Create an issue](https://github.com) with details
- 📸 Include screenshots/logs
- 🔄 Specify reproduction steps

### Feature Requests
- 💡 [Start a discussion](https://github.com)
- 📝 Describe use case clearly
- 🎯 Explain expected behavior

---

## 🌟 Show Your Support

If you find this project useful:

```
⭐ Star this repository
🔗 Share with your network
💬 Provide feedback
🤝 Contribute improvements
```

---

<div align="center">

### 🎉 Ready to Analyze Your Logs?

**[Get Started Now →](QUICKSTART.md)**

Made with 💚 by developers, for system admins & security analysts

[⬆ Back to top](#-universal-log-analyzer)

</div>
