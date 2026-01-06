# 🚀 Quick Start Guide - Universal Log Analyzer

## ⚡ Get Started in 3 Minutes

### Step 1: Setup Environment (1 minute)

Open PowerShell in the project directory and run:

```powershell
# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Step 2: Run the Application (30 seconds)

```powershell
python run.py
```

You should see:
```
* Running on http://127.0.0.1:5000
* Debug mode: on
```

### Step 3: Access the Application (30 seconds)

Open your browser and go to: **http://localhost:5000**

---

## 📝 First-Time Usage

### Test with Sample Logs

1. Click **Upload** in the navigation
2. Click **Sample Syslog** (or USB/Network) to download
3. Upload the downloaded sample file
4. View the **Dashboard** with analytics!

### Upload Your Own Logs

1. Navigate to **Upload**
2. Drag & drop your log file or click **Choose File**
3. Select log type or use **Auto-detect**
4. Click **Upload and Analyze**

---

## 🎯 Quick Feature Tour

### Home Page (`/`)
- View statistics overview
- See recent uploads
- Access features

### Upload Page (`/upload`)
- Upload log files (max 16MB)
- Auto-detect log type
- Download sample logs

### Dashboard (`/dashboard`)
- Interactive charts
- Statistics cards
- Search & filter
- View log entries

### Export Page (`/export`)
- Download as CSV
- Export to JSON
- Save as Excel

---

## 🔧 Common Commands

### Start the Application
```powershell
python run.py
```

### Stop the Application
Press `Ctrl+C` in the terminal

### Reset Database
```powershell
Remove-Item logs.db
python run.py
```

### Deactivate Virtual Environment
```powershell
deactivate
```

---

## 📊 Test the Analyzer

### 1. Test Syslog Analysis
- Upload `sample_syslog.log`
- Check severity distribution chart
- Filter by ERROR level
- Export to CSV

### 2. Test USB Log Analysis
- Upload `sample_usb.log`
- View connection/disconnection events
- Check device distribution
- Export to JSON

### 3. Test Network Log Analysis
- Upload `sample_network.log`
- View protocol distribution
- Check top source IPs
- Filter by date range

---

## ❓ Troubleshooting

### "No module named 'flask'"
```powershell
pip install -r requirements.txt
```

### Port 5000 already in use
Edit `run.py` and change port:
```python
app.run(debug=True, port=5001)
```

### Database errors
```powershell
Remove-Item logs.db -Force
python run.py
```

---

## 🎓 Project Demo Script

For presentations or demonstrations:

1. **Introduction** (30 sec)
   - "Universal Log Analyzer - analyzes syslog, USB, and network logs"

2. **Upload Demo** (1 min)
   - Show drag & drop
   - Demonstrate auto-detection
   - Upload sample syslog

3. **Dashboard Demo** (2 min)
   - Show statistics cards
   - Explain charts (severity, timeline)
   - Demonstrate filtering
   - Show log entries table

4. **Export Demo** (1 min)
   - Show export options
   - Download CSV
   - Open in Excel

5. **Features Summary** (30 sec)
   - 3 log types supported
   - Auto-detection
   - Interactive visualizations
   - Multiple export formats

**Total Time: ~5 minutes**

---

## 📚 Next Steps

After running the basic application:

1. ✅ Test with all three sample log types
2. ✅ Try searching and filtering
3. ✅ Export data in different formats
4. ✅ Upload your own log files
5. ✅ Customize configuration in `config.py`

---

## 🎯 Key Features to Highlight

For your final year project presentation:

### Technical Features
- Flask framework with MVC architecture
- Regex-based log parsing
- SQLAlchemy ORM for database
- Pandas for data processing
- Plotly for visualizations

### User Features
- Intuitive drag-and-drop upload
- Automatic log type detection
- Real-time statistics
- Advanced filtering
- Multiple export formats

### Security Features
- File type validation
- Size limits
- Secure filename handling
- Input sanitization

---

## 💡 Tips

- **Sample Logs**: Use the included samples to demonstrate
- **Large Files**: Test with files up to 16MB
- **Performance**: Works best with files under 10,000 entries
- **Browser**: Use Chrome or Firefox for best experience
- **Mobile**: Responsive design works on phones/tablets

---

**Ready to analyze some logs! 🚀**

For detailed documentation, see [README.md](README.md)
