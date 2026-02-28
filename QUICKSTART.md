# Quick Start Guide - Web Attack Forensics Dashboard

## 🚀 Getting Started in 5 Minutes

### Step 1: Install Dependencies
```powershell
cd c:\Users\renpa\OneDrive\Desktop\web_detect_forensic
pip install -r requirements.txt
```

### Step 2: Start MongoDB
```powershell
# Make sure MongoDB is running (default: localhost:27017)
mongod
```

### Step 3: Run the Application
```powershell
python app.py
```

You should see:
```
 * Running on http://127.0.0.1:5000
 * WARNING: This is a development server.
```

### Step 4: Open Dashboard
Open your browser and go to: **http://127.0.0.1:5000/**

### Step 5: Generate Logs
Click the **⚡ Generate Logs** button to populate the dashboard with attack logs.

---

## 📊 What You'll See

### Stats Cards (Top Section)
- **Total Attacks Detected**: 200 (all-time)
- **Recent (7 Days)**: Shows logs from last week
- **SQL Injection**: Count of SQLi attacks
- **XSS Attacks**: Count of XSS attacks
- **Directory Traversal**: Path traversal attempts
- **Phishing**: Phishing attack attempts

### Charts (Middle Section)
1. **Attack Type Distribution** - Pie chart showing % of each attack type
2. **Top Attacker IPs** - Bar chart of top 10 attackers by hashed IP

### Forensic Logs (Bottom Section)
- Filterable table showing all attack logs
- Click **ALL**, **SQLi**, **XSS**, **DIR TRAVERSAL**, or **PHISHING** to filter
- Each log shows:
  - **Timestamp**: When attack occurred
  - **Hashed IP**: SHA-256 hashed source IP (tamper-proof)
  - **Attack Type**: Color-coded badge
  - **URL/Payload**: The malicious request

---

## 🔐 Key Features Explained

### 1. Attack Detection
Only 4 main attack types are detected:
- **SQLi** (Red) - SQL Injection attacks
- **XSS** (Orange) - Cross-site scripting
- **Dir Traversal** (Purple) - Path traversal
- **Phishing** (Cyan) - Phishing attempts

### 2. IP Hashing
- Source IPs are hashed using SHA-256
- Hash is one-way (can't reverse to get original IP)
- Same attack always produces same hashed IP
- Prevents IP tampering in logs

### 3. Forensic Logs
- Stored in MongoDB with timestamps
- Each log includes: hashed_ip, attack_type, url, raw_text, timestamp
- Can be exported to CSV for further analysis

---

## 📁 File Structure
```
web_detect_forensic/
├── app.py              ← Flask server (run this)
├── detectors.py        ← Attack detection logic
├── database.py         ← MongoDB connection
├── export_csv.py       ← CSV export
├── requirements.txt    ← Python packages
├── datasets/merged_dataset.csv    ← Source data
├── templates/dashboard.html       ← Dashboard UI
├── exports/            ← Generated CSV files
└── README.md          ← Full documentation
```

---

## 🎯 Common Tasks

### Generate New Logs
Click **⚡ Generate Logs** button or call:
```powershell
python -c "from detectors import generate_forensic_log; generate_forensic_log()"
```

### Export Logs to CSV
Click **⬇ Export CSV** button
- File saved in `exports/forensic_logs_YYYYMMDD_HHMMSS.csv`

### Filter Logs by Type
Click the colored tags in the Forensic Logs section:
- **ALL** - Show all attacks
- **SQLi** - SQL Injection only
- **XSS** - XSS only
- **DIR TRAVERSAL** - Directory traversal only
- **PHISHING** - Phishing only

### Refresh Dashboard
Click **↻ Refresh** button to reload stats and logs

---

## 🧪 Test the Detection

Test that detection works correctly:
```powershell
python -c "
from detectors import classify_attack

tests = [
    ('id=1 UNION SELECT * FROM users', 'sqli'),
    ('<script>alert(1)</script>', 'xss'),
    ('../../../etc/passwd', 'directory_traversal'),
    ('login?password=123', 'phishing'),
    ('/normal/page.php', 'unknown'),
]

for payload, expected in tests:
    result = classify_attack(payload)
    status = '✓' if result == expected else '✗'
    print(f'{status} {expected:20} → {result}')
"
```

---

## ⚠️ Troubleshooting

### MongoDB Connection Failed
**Error**: `ServerSelectionTimeoutError`

**Solution**: Start MongoDB
```powershell
# Windows PowerShell
mongod
```

### No Logs Showing
**Problem**: Dashboard shows "Load logs to view forensic data"

**Solution**: Click **⚡ Generate Logs** button

### Charts Empty
**Problem**: Charts show no data

**Solution**: 
1. Generate logs first
2. Refresh page (Ctrl+R)
3. Check browser console (F12) for errors

### Port Already in Use
**Error**: `Address already in use`

**Solution**: App is already running or port 5000 is busy
```powershell
# Kill the process on port 5000
Get-Process | Where-Object {$_.Id -eq (netstat -ano | Select-String ":5000" | ForEach-Object {$_ -split '\s+' | Select-Object -Last 1})} | Stop-Process
```

---

## 📈 Example Workflows

### Workflow 1: Generate and Analyze
1. Start app: `python app.py`
2. Open browser: `http://127.0.0.1:5000/`
3. Click **Generate Logs**
4. View attack distribution in charts
5. Filter logs by attack type
6. Export to CSV: Click **Export CSV**

### Workflow 2: Monitor Attacks
1. Keep dashboard open
2. Click **Refresh** to update stats
3. Watch top attackers change
4. Filter suspicious attack types
5. Investigate URLs by hovering

### Workflow 3: Forensic Analysis
1. Generate logs
2. Export to CSV
3. Open in Excel/Analytics tool
4. Analyze patterns by:
   - Attack type
   - Hashed IP (attacker)
   - Timestamp (when attacks occurred)
   - URL patterns

---

## 📞 Getting Help

1. **Check README.md** - Full documentation
2. **Check console** - Browser F12 for JavaScript errors
3. **Check MongoDB** - Ensure it's running
4. **Check logs** - Terminal output from `python app.py`

---

## 🎓 Learning More

The detection logic is in `detectors.py`:
- `detect_sqli()` - SQL Injection patterns
- `detect_xss()` - XSS patterns
- `detect_dir_traversal()` - Directory traversal patterns
- `detect_phishing()` - Phishing heuristics
- `classify_attack()` - Combines all detectors

The dashboard is in `templates/dashboard.html`:
- Responsive design with dark theme
- Real-time chart updates
- Clickable filters for logs

---

## ✅ You're Ready!

Your forensics dashboard is now fully functional. It can:
- ✓ Detect 4 types of web attacks
- ✓ Hash IPs for security
- ✓ Store logs in MongoDB
- ✓ Display professional dashboard
- ✓ Filter logs by attack type
- ✓ Export data to CSV

**Next step**: Click **⚡ Generate Logs** and explore the dashboard!

---

*Web Attack Forensics Dashboard v1.0 - December 2025*
