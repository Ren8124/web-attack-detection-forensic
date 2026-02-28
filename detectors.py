import pandas as pd
from database import get_db
from datetime import datetime, timedelta
import hashlib
import re

# Simple constant salt for hashing IPs. In production, move to env var or secure store.
_SECRET_SALT = "web_forensic_salt_2025"


def _hash_value(value: str) -> str:
    h = hashlib.sha256()
    h.update((value + _SECRET_SALT).encode("utf-8"))
    return h.hexdigest()


def _deterministic_ip_from_text(text: str) -> str:
    # Derive a deterministic pseudo-IP from the text content to simulate source IPs.
    digest = hashlib.sha256(text.encode("utf-8")).digest()
    # Use first 4 bytes to form an IPv4 address, avoid 0 and 255 extremes
    octets = [str((b % 250) + 1) for b in digest[:4]]
    return ".".join(octets)


def detect_sqli(text: str) -> bool:
    patterns = [r"\bUNION\b", r"\bSELECT\b.*\bFROM\b", r"\bDROP\b", r"--", r"\bOR\b.*=", r"\bAND\b.*=", r"\bINSERT\b", r"\bUPDATE\b", r"/\*", r"\*/", r";\s*DROP", r"exec\s*\(", r"execute\s*\("]
    combined = re.compile("(" + ")|(".join(patterns) + ")", re.IGNORECASE)
    return bool(combined.search(text))


def detect_xss(text: str) -> bool:
    # Look for script tags, encoded <script>, javascript: or event handlers
    if re.search(r"<\s*script|%3Cscript%3E|javascript:|onerror=|onload=|<img|<svg|on\w+\s*=", text, re.IGNORECASE):
        return True
    return False


def detect_dir_traversal(text: str) -> bool:
    # Check for directory traversal patterns
    if re.search(r"(\.\./)|(\.\.%2f)|(%2e%2e%2f)|/etc/passwd|/etc/shadow|/proc/|/sys/|\\\.\.\\", text, re.IGNORECASE):
        return True
    return False


def detect_phishing(text: str) -> bool:
    # Heuristic: presence of login/account/confirm + sensitive param names
    login_keywords = r"login|signin|sign-in|account|secure|confirm|verify|autenticar|authenticate|password|pwd|email"
    sensitive_patterns = r"(login|autenticar|password|pwd|email|token|ntc).*=|=(.*?)(password|pwd|email|token)"
    
    # Check for login forms with parameters
    if re.search(login_keywords, text, re.IGNORECASE) and re.search(sensitive_patterns, text, re.IGNORECASE):
        return True
    # also mark URLs that include '@' before host (user@host) as suspicious
    if re.search(r"@[^/]+/", text):
        return True
    return False


def _get_text_score_for_attack(text: str) -> dict:
    """Score text against each attack type to classify undetected payloads"""
    scores = {
        'sqli': 0,
        'xss': 0,
        'directory_traversal': 0,
        'phishing': 0
    }
    
    # SQLi scoring
    sqli_keywords = [r'\bunion\b', r'\bselect\b', r'\bfrom\b', r'\bwhere\b', r'\bdrop\b', 
                     r'\binsert\b', r'\bupdate\b', r'\bdelete\b', r'\bor\s', r'\band\s']
    for pattern in sqli_keywords:
        if re.search(pattern, text, re.IGNORECASE):
            scores['sqli'] += 1
    
    # XSS scoring
    xss_keywords = [r'<', r'>', r'script', r'javascript', r'on\w+\s*=', r'%3c', r'%3e']
    for pattern in xss_keywords:
        if re.search(pattern, text, re.IGNORECASE):
            scores['xss'] += 1
    
    # Directory traversal scoring
    dir_keywords = [r'\.\./', r'\.\.\%', r'/etc/', r'/proc/', r'/sys/']
    for pattern in dir_keywords:
        if re.search(pattern, text, re.IGNORECASE):
            scores['directory_traversal'] += 1
    
    # Phishing scoring
    phishing_keywords = [r'login', r'password', r'pwd', r'email', r'autenticar', r'authenticate']
    for pattern in phishing_keywords:
        if re.search(pattern, text, re.IGNORECASE):
            scores['phishing'] += 1
    
    return scores


def classify_attack(text: str) -> str:
    # Return one of: 'sqli', 'xss', 'directory_traversal', 'phishing'
    # Priority order: SQLi > XSS > Dir Traversal > Phishing
    if detect_sqli(text):
        return "sqli"
    if detect_xss(text):
        return "xss"
    if detect_dir_traversal(text):
        return "directory_traversal"
    if detect_phishing(text):
        return "phishing"
    
    # Fallback: score based approach for undetected payloads
    scores = _get_text_score_for_attack(text)
    best_match = max(scores, key=scores.get)
    
    # If all scores are 0, default to phishing (common web attack)
    if scores[best_match] == 0:
        return "phishing"
    
    return best_match


def generate_forensic_log(sample_n: int = None):
    """Read `datasets/merged_dataset.csv`, use ALL rows (or sample_n if specified),
    classify attacks, compute deterministic IP, hash it, and store logs in MongoDB.
    
    Args:
        sample_n: Number of samples to use. If None, uses ALL rows from dataset.
    """
    db = get_db()
    # Use the merged dataset present in the workspace
    print("[*] Loading dataset...")
    dataset = pd.read_csv("datasets/merged_dataset.csv", names=["text", "label"], header=0, dtype=str, keep_default_na=False)
    
    print(f"[*] Dataset loaded: {len(dataset)} total rows")
    
    # Use all rows if sample_n is None, otherwise use specified sample
    if sample_n is None:
        sample_data = dataset
        print(f"[*] Using ALL {len(dataset)} rows from dataset")
    else:
        sample_n = min(sample_n, len(dataset))
        sample_data = dataset.sample(n=sample_n, random_state=42)
        print(f"[*] Using {sample_n} samples from dataset")

    logs = []
    now = datetime.utcnow()
    
    print("[*] Classifying attacks...")
    for idx, (_, row) in enumerate(sample_data.iterrows()):
        if (idx + 1) % 50000 == 0:
            print(f"[*] Processed {idx + 1}/{len(sample_data)} logs...")
        
        text = row.get("text", "")
        url = text.split(" ")[0] if text else ""
        ip = _deterministic_ip_from_text(text)
        hashed_ip = _hash_value(ip)
        attack_type = classify_attack(text)

        log = {
            "hashed_ip": hashed_ip,
            "attack_type": attack_type,
            "url": url,
            "raw_text": text,
            "timestamp": now
        }
        logs.append(log)

    # Replace collection with fresh logs for reproducibility
    print("[*] Clearing old logs from database...")
    db.forensic_logs.delete_many({})
    
    if logs:
        print(f"[*] Inserting {len(logs)} logs into MongoDB...")
        db.forensic_logs.insert_many(logs)
        print(f"[+] Successfully inserted {len(logs)} forensic logs!")
        
        # Print attack type distribution
        from collections import Counter
        type_counts = Counter([log['attack_type'] for log in logs])
        print("[+] Attack Type Distribution:")
        for attack_type, count in sorted(type_counts.items()):
            percentage = (count / len(logs)) * 100
            print(f"    {attack_type}: {count} ({percentage:.1f}%)")


def get_dashboard_stats(recent_hours: int = 168):
    db = get_db()

    total = db.forensic_logs.count_documents({})
    threshold = datetime.utcnow() - timedelta(hours=recent_hours)
    recent = db.forensic_logs.count_documents({"timestamp": {"$gte": threshold}})

    attack_types = list(db.forensic_logs.aggregate([
        {"$group": {"_id": "$attack_type", "count": {"$sum": 1}}}
    ]))

    top_attackers = list(db.forensic_logs.aggregate([
        {"$group": {
            "_id": "$hashed_ip",
            "count": {"$sum": 1},
            "attack_types": {"$addToSet": "$attack_type"},
            "last_seen": {"$max": "$timestamp"}
        }},
        {"$sort": {"count": -1}},
        {"$limit": 10}
    ]))

    # recent logs for display with balanced attack types (12-13 of each type)
    recent_logs = []
    attack_types_list = ["sqli", "xss", "directory_traversal", "phishing"]
    logs_per_type = 12
    
    for attack_type in attack_types_list:
        type_logs = list(db.forensic_logs.find(
            {"timestamp": {"$gte": threshold}, "attack_type": attack_type}, 
            {"_id": 0}
        ).sort("timestamp", -1).limit(logs_per_type))
        recent_logs.extend(type_logs)
    
    # Sort all by timestamp, most recent first
    recent_logs.sort(key=lambda x: x.get("timestamp", ""), reverse=True)

    return {
        "total_attacks": total,
        "recent_attacks": recent,
        "attack_types": attack_types,
        "top_attackers": top_attackers,
        "recent_logs": recent_logs
    }
