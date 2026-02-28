from flask import Flask, render_template, jsonify, send_file
from detectors import generate_forensic_log, get_dashboard_stats
from database import forensic_logs_collection
from datetime import datetime
import threading
import pandas as pd
import os
import csv

app = Flask(__name__)

# Auto-load forensic logs on startup (in background thread)
def initialize_logs():
    print("[*] Initializing forensic logs...")
    try:
        count = forensic_logs_collection.count_documents({})
        if count == 0:
            print("[*] No logs found. Generating forensic logs from dataset...")
            print("[*] This may take 2-5 minutes for the first time...")
            generate_forensic_log()
            print("[+] Logs generated successfully!")
        else:
            print(f"[+] Found {count} existing forensic logs")
    except Exception as e:
        print(f"[!] Error during initialization: {e}")

# Start log generation in background thread
init_thread = threading.Thread(target=initialize_logs, daemon=True)
init_thread.start()

@app.route("/")
def dashboard():
    stats = get_dashboard_stats()
    return render_template("dashboard.html", stats=stats)

@app.route("/api/stats")
def api_stats():
    stats = get_dashboard_stats()
    return jsonify(stats)

@app.route("/api/export/csv")
def export_csv():
    """Export all forensic logs as CSV file"""
    try:
        print("[*] Exporting all logs to CSV...")
        total = forensic_logs_collection.count_documents({})
        print(f"[*] Total logs to export: {total}")
        
        # Create exports directory
        os.makedirs("exports", exist_ok=True)
        
        # Export directly to CSV in chunks without loading all in memory
        filename = f'exports/forensic_logs_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
        
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            writer = None
            batch_size = 10000
            processed = 0
            
            for i in range(0, total, batch_size):
                batch = list(forensic_logs_collection.find({}, {"_id": 0}).sort("timestamp", -1).skip(i).limit(batch_size))
                
                if not batch:
                    continue
                
                if writer is None:
                    fieldnames = batch[0].keys()
                    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                    writer.writeheader()
                
                writer.writerows(batch)
                processed += len(batch)
                print(f"[*] Processed {processed}/{total} logs")
        
        print(f"[+] CSV saved: {filename}")
        
        # Return file for download
        return send_file(
            filename,
            mimetype='text/csv',
            as_attachment=True,
            download_name=f'forensic_logs_ALL_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
        )
    except Exception as e:
        print(f"[ERROR] CSV Export Failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500

@app.route("/api/export/report")
def export_report():
    """Generate and download forensic report with logs"""
    try:
        print("[*] Generating forensic report...")
        
        total = forensic_logs_collection.count_documents({})
        print(f"[*] Total logs in database: {total}")
        
        # Get attack type statistics
        print("[*] Calculating statistics...")
        attack_counts_pipeline = list(forensic_logs_collection.aggregate([
            {"$group": {"_id": "$attack_type", "count": {"$sum": 1}}}
        ]))
        attack_counts = {item['_id']: item['count'] for item in attack_counts_pipeline}
        
        # Build stats HTML
        stats_html = ""
        for attack_type in sorted(attack_counts.keys()):
            count = attack_counts[attack_type]
            stats_html += f"<div class='stat-box'><h3>{attack_type.upper()}</h3><div class='value'>{count:,}</div></div>"
        
        # Load and process logs in batches to avoid memory issues
        print("[*] Loading logs in batches...")
        limit = 50000  # Limit report to 50K logs for performance
        logs_count = min(limit, total)
        
        logs_html = ""
        batch_size = 5000
        processed = 0
        
        for i in range(0, logs_count, batch_size):
            batch = list(forensic_logs_collection.find({}, {"_id": 0}).sort("timestamp", -1).skip(i).limit(batch_size))
            
            for log in batch:
                timestamp = str(log.get('timestamp', 'N/A'))[:19]
                attack_type = str(log.get('attack_type', 'unknown')).upper()
                hashed_ip = str(log.get('hashed_ip', 'N/A'))[:30]
                url = str(log.get('url', 'N/A'))[:60]
                
                logs_html += f"<tr><td>{timestamp}</td><td>{attack_type}</td><td>{hashed_ip}</td><td>{url}</td></tr>"
            
            processed += len(batch)
            print(f"[*] Processed {processed}/{logs_count} logs")
        
        # Create HTML report
        print("[*] Building HTML report...")
        html_content = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Forensic Report</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }}
        .container {{ max-width: 1400px; margin: 0 auto; background: white; padding: 20px; border-radius: 5px; }}
        h1 {{ color: #333; border-bottom: 3px solid #ef4444; padding-bottom: 10px; }}
        h2 {{ color: #333; margin-top: 20px; }}
        .info {{ background: #f0f0f0; padding: 10px; border-radius: 5px; margin: 10px 0; }}
        .stat-box {{ display: inline-block; margin: 10px; padding: 15px; background: #f0f0f0; border-radius: 5px; min-width: 150px; }}
        .stat-box h3 {{ margin: 0; font-size: 12px; color: #666; }}
        .stat-box .value {{ font-size: 24px; font-weight: bold; color: #333; }}
        table {{ width: 100%; border-collapse: collapse; margin-top: 20px; font-size: 12px; }}
        th {{ background: #333; color: white; padding: 10px; text-align: left; font-weight: bold; }}
        td {{ padding: 8px; border-bottom: 1px solid #ddd; }}
        tr:nth-child(even) {{ background: #f9f9f9; }}
        tr:hover {{ background: #f0f0f0; }}
        .footer {{ margin-top: 30px; padding-top: 20px; border-top: 1px solid #ddd; font-size: 12px; color: #666; }}
        .warning {{ background: #fff3cd; border: 1px solid #ffc107; padding: 10px; border-radius: 5px; margin: 10px 0; }}
    </style>
</head>
<body>
    <div class="container">
        <h1>Web Attack Forensics Report</h1>
        
        <div class="info">
            <p><strong>Generated:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
            <p><strong>Total Logs in Database:</strong> {total:,}</p>
            <p><strong>Logs Shown in Report:</strong> {logs_count:,}</p>
        </div>
        
        <div class="warning">
            <strong>📊 Note:</strong> This report shows {logs_count:,} most recent logs. To analyze ALL {total:,} logs, use the <strong>Export CSV</strong> button to download the complete dataset.
        </div>
        
        <h2>Attack Type Statistics (All {total:,} Logs)</h2>
        <div>
            {stats_html}
        </div>
        
        <h2>Recent Forensic Logs ({logs_count:,} shown)</h2>
        <table>
            <thead>
                <tr>
                    <th>Timestamp</th>
                    <th>Attack Type</th>
                    <th>Hashed IP</th>
                    <th>URL / Payload</th>
                </tr>
            </thead>
            <tbody>
                {logs_html}
            </tbody>
        </table>
        
        <div class="footer">
            <p><strong>Report Type:</strong> Forensic Investigation Report</p>
            <p><strong>Statistics:</strong> Based on all {total:,} logs</p>
            <p><strong>Data Preview:</strong> First {logs_count:,} logs displayed</p>
            <p style="margin-top: 10px; color: #999; font-size: 11px;">
                Use browser print (Ctrl+P) to save as PDF. For complete data analysis, export CSV file which contains all {total:,} logs.
            </p>
        </div>
    </div>
</body>
</html>"""
        
        # Save to file
        print("[*] Saving report...")
        os.makedirs("exports", exist_ok=True)
        report_file = f'exports/forensic_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.html'
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        print(f"[+] Report saved: {report_file}")
        
        # Send file
        return send_file(
            report_file,
            mimetype='text/html',
            as_attachment=True,
            download_name=f'forensic_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.html'
        )
    except Exception as e:
        print(f"[ERROR] Report generation failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(debug=False, threaded=True)
