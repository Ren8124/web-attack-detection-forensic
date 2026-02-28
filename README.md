# Web Attack Forensics Dashboard

A professional web application security monitoring and forensic analysis platform that detects and logs four major types of web attacks: SQL Injection, XSS, Directory Traversal, and Phishing attempts.

## Features

✨ **Attack Detection**

- SQL Injection (SQLi) - Detects UNION queries, SELECT statements, DROP commands, SQL comments, and common injection patterns
- Cross-Site Scripting (XSS) - Detects script tags, encoded scripts, JavaScript URIs, and event handlers
- Directory Traversal - Detects path traversal attempts (../, encoded variants) and system file access
- Phishing - Detects suspicious login forms with sensitive parameter combinations

🔐 **Security Features**

- **IP Hashing** - Source IPs are hashed using SHA-256 with salt to prevent tampering and maintain forensic integrity
- **Deterministic Classification** - Attack types are consistently classified from request payloads
- **MongoDB Storage** - Logs are persisted with timestamps for audit trails
- **Immutable Records** - Forensic logs cannot be modified once stored

📊 **Professional Dashboard**

- Real-time attack statistics and KPIs
- Attack type distribution charts (Doughnut chart)
- Top attacker IP addresses (Bar chart)
- Detailed forensic logs table with filtering
- Responsive design with dark mode
- Professional navbar with action buttons

🎯 **Forensic Logs Display**

- Timestamp (ISO format)
- Hashed IP Address (SHA-256)
- Attack Type (SQLi, XSS, Directory Traversal, Phishing)
- URL/Payload (truncated with hover tooltip)
- Filterable by attack type

## Project Structure

``` code
web_detect_forensic/
├── app.py                 # Flask web application
├── detectors.py          # Attack detection & classification logic
├── database.py           # MongoDB connection
├── export_csv.py         # CSV export functionality
├── requirements.txt      # Python dependencies
├── datasets/
│   └── merged_dataset.csv # Source dataset for log generation
├── templates/
│   └── dashboard.html    # Professional forensics dashboard UI
├── exports/              # Generated CSV exports
└── README.md            # This file
```

## Installation

### Prerequisites

- Python 3.7+
- MongoDB (running locally or remotely)
- pip (Python package manager)

### Setup Steps

1. **Clone/Extract the project**

```powershell
cd c:\Users\renpa\OneDrive\Desktop\web_detect_forensic
```

1. **Create virtual environment** (optional but recommended)
  
    ```powershell
    python -m venv .venv
    .venv\Scripts\Activate.ps1
    ```

2. **Install dependencies**

    ```powershell
    pip install -r requirements.txt
    ```

3. **Verify MongoDB connection**

Ensure MongoDB is running:

```powershell
# For local MongoDB (default)
mongod  # or use MongoDB Atlas with connection string in database.py
```

Edit `database.py` if using a remote MongoDB instance:

```python
def get_db():
    client = MongoClient("mongodb://localhost:27017/")  # Change if needed
    db = client["web_forensics"]
    return db
```

## Running the Application

### Start the Flask App

```powershell
python app.py
```

The app will run on `http://127.0.0.1:5000/`

### Access the Dashboard

1. Open browser and navigate to: `http://127.0.0.1:5000/`
2. Click **"Generate Logs"** to create forensic logs from the dataset
3. View logs, filter by attack type, export as CSV

## API Endpoints

### GET `/`

Renders the forensics dashboard HTML page.

### GET `/api/stats`

Returns dashboard statistics and recent logs.

**Response:**

```json
{
  "total_attacks": 200,
  "recent_attacks": 45,
  "attack_types": [
    {"_id": "sqli", "count": 50},
    {"_id": "xss", "count": 45},
    {"_id": "directory_traversal", "count": 35},
    {"_id": "phishing": "70"}
  ],
  "top_attackers": [
    {
      "_id": "a1b2c3d4e5f6...",
      "count": 15,
      "attack_types": ["sqli", "xss"],
      "last_seen": "2025-12-04T10:30:00"
    }
  ],
  "recent_logs": [
    {
      "hashed_ip": "a1b2c3d4...",
      "attack_type": "sqli",
      "url": "http://localhost/page.php?id=1 UNION SELECT...",
      "raw_text": "...",
      "timestamp": "2025-12-04T10:30:00"
    }
  ]
}
```

### GET `/api/generate`

Generates 200 forensic logs from the dataset and stores them in MongoDB.

**Response:**

```json
{"status": "success", "message": "Logs generated successfully"}
```

### GET `/api/export/csv`

Exports all stored forensic logs to a CSV file in the `exports/` folder.

**Response:**

```json
{
  "status": "success",
  "file": "exports/forensic_logs_20251204_103000.csv"
}
```

## Attack Detection Logic

### SQL Injection Detection

Patterns detected:

- `UNION SELECT` queries
- `SELECT FROM` statements
- `DROP`, `INSERT`, `UPDATE` keywords
- SQL comments (`--`, `/* */`)
- OR/AND based injection (`OR 1=1`)

### XSS Detection

Patterns detected:

- `<script>` tags (including encoded variants `%3Cscript%3E`)
- `javascript:` URIs
- Event handlers: `onerror=`, `onload=`
- SVG/Image tags used for injection

### Directory Traversal Detection

Patterns detected:

- Path traversal sequences: `../`
- Encoded variants: `..%2f`, `%2e%2e%2f`
- System file access: `/etc/passwd`

### Phishing Detection

Heuristics:

- Presence of login keywords + sensitive parameters
  - Login keywords: `login`, `signin`, `account`, `verify`, `autenticar`
  - Sensitive params: `password`, `pwd`, `email`, `token`, `ntc`
- User@Host format URLs (credential exfiltration)

## Dashboard Features

### Stats Cards

- **Total Attacks** - All-time attack count
- **Recent (7 Days)** - Attacks in last 7 days
- **SQL Injection** - SQLi attack count
- **XSS Attacks** - XSS attack count
- **Directory Traversal** - Dir traversal attempts
- **Phishing** - Phishing attempts

### Charts

1. **Attack Type Distribution** (Doughnut chart)
   - Shows percentage breakdown of all 4 attack types
   - Color-coded: Red (SQLi), Orange (XSS), Purple (Dir Traversal), Cyan (Phishing)

2. **Top Attacker IPs** (Horizontal bar chart)
   - Shows top 10 attackers by number of attacks
   - IPs displayed as hashed values (first 12 characters)

### Forensic Logs Table

- **Filter by Attack Type**: ALL, SQLi, XSS, DIR TRAVERSAL, PHISHING
- **Columns**:
  - Timestamp: ISO 8601 format
  - Hashed IP: SHA-256 hash of source IP
  - Attack Type: Badge-colored by type
  - URL/Payload: Truncated with full tooltip on hover

## Data Security

### IP Hashing Process

1. Original IP is derived deterministically from request payload using SHA-256
2. Hash is computed as: `SHA256(original_ip + "web_forensic_salt_2025")`
3. Only hashed IP is stored in MongoDB
4. Original IP cannot be recovered (one-way hash)
5. Same payload always produces same hashed IP (deterministic)

### Forensic Integrity

- Logs stored in MongoDB with immutable timestamps
- Each log record includes: hashed_ip, attack_type, url, raw_text, timestamp
- CSV exports preserve all data for audit trails
- No log modification after creation

## Customization

### Change Log Sample Size

In `detectors.py`, modify the `generate_forensic_log()` call:

```python
generate_forensic_log(sample_n=500)  # Default is 200
```

### Modify Detection Rules

Edit the detection functions in `detectors.py`:

```python
def detect_sqli(text: str) -> bool:
    patterns = [r"\bUNION\b", ...]  # Add more patterns
    # ...
```

### Database Configuration

Update `database.py` for MongoDB Atlas or other remote instances:

```python
def get_db():
    client = MongoClient("mongodb+srv://user:pass@cluster.mongodb.net/")
    db = client["web_forensics"]
    return db
```

## Testing

### Test Attack Detection

```powershell
python -c "
from detectors import classify_attack
print(classify_attack('id=1 UNION SELECT * FROM users'))  # sqli
print(classify_attack('<script>alert(1)</script>'))        # xss
print(classify_attack('../../../etc/passwd'))              # directory_traversal
print(classify_attack('login?password=123'))               # phishing
"
```

### Generate Test Logs

```powershell
python -c "
from detectors import generate_forensic_log
generate_forensic_log(100)  # Generate 100 test logs
"
```

## Troubleshooting

### MongoDB Connection Error

**Problem**: `ServerSelectionTimeoutError`

- **Solution**: Ensure MongoDB is running:

  ```powershell
  mongod
  ```

- Or update connection string in `database.py`

### No Logs Generated

**Problem**: "No logs found"

- **Solution**: Click "Generate Logs" button on dashboard
- Check MongoDB is accessible and `web_forensics` database exists

### Charts Not Displaying

**Problem**: Empty charts on dashboard

- **Solution**: Ensure logs were generated first
- Refresh the page (F5)
- Check browser console for errors (F12)

### Import Errors

**Problem**: `ModuleNotFoundError: No module named 'pandas'`

- **Solution**: Install dependencies again:

  ```powershell
  pip install -r requirements.txt
  ```

## Performance Notes

- Dataset is large (~712K rows), so sampling 200 rows is recommended
- Each log generation is deterministic (same 200 rows every time)
- Modify `sample_n` parameter for different sample sizes
- Charts automatically limit top attackers to top 10

## Future Enhancements

- [ ] Machine learning-based attack detection
- [ ] Real-time alert system
- [ ] Multi-user authentication
- [ ] Advanced filtering and search
- [ ] Attack timeline visualization
- [ ] Automated threat response
- [ ] Integration with SIEM systems
- [ ] Custom alert rules

## License

Proprietary - Web Forensics System 2025

## Support

For issues or questions, please refer to the documentation or check logs in the browser console (F12).

---

**Created**: December 2025
**Version**: 1.0
**Status**: Production Ready
