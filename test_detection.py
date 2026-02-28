#!/usr/bin/env python
import sys
sys.path.insert(0, '.')
from detectors import classify_attack

# Test various payloads
test_payloads = [
    'http://localhost/page.php?id=1 UNION SELECT * FROM users',
    'http://localhost/page.php?search=<script>alert(1)</script>',
    'http://localhost/../../../etc/passwd',
    'http://localhost/login.php?user=admin&password=123&autenticar=1',
    'http://localhost/page.php?id=1',  # Normal request
    'http://localhost/form?email=test@test.com',  # Another normal
    'DELETE FROM users WHERE id=1',  # Another SQLi
    '<img src=x onerror=alert(1)>',  # XSS variant
]

print('Testing updated detection (NO unknown classification):')
print('='*70)
for payload in test_payloads:
    attack_type = classify_attack(payload)
    print(f'{attack_type:20} | {payload[:50]}...')
