#!/usr/bin/env python3
"""
Tenable Exposure Alert Notifier - Single Crown Jewel Alert Test
Sends ONE test alert for a critical vulnerability on a crown jewel asset
"""

import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.utils import formatdate, make_msgid
from datetime import datetime
import os
import sys

print("="*70)
print("Tenable Exposure Alert Notifier - Crown Jewel Alert Test")
print("="*70)
print()

# SMTP Configuration
SMTP_HOST = os.environ.get('SMTP_HOST', 'smtp.gmail.com')
SMTP_PORT = int(os.environ.get('SMTP_PORT', '587'))
SMTP_USERNAME = os.environ.get('SMTP_USERNAME', 'dpickens@tenable.com')
SMTP_PASSWORD = os.environ.get('SMTP_PASSWORD', 'xheqwsuxgioyadxq')
SMTP_FROM = SMTP_USERNAME
SMTP_TO = SMTP_USERNAME

print("Configuration:")
print(f"  SMTP: {SMTP_HOST}:{SMTP_PORT} (STARTTLS)")
print(f"  From: {SMTP_FROM}")
print(f"  To: {SMTP_TO}")
print()

print("[1/3] Connecting to Tenable via MCP Server...")
print("      (Simulating - will use real data in production)")
print()

# Simulated crown jewel asset data from your environment
# In production, this would come from Tenable MCP/API calls
crown_jewel = {
    'asset_id': '17650dcf-2aa0-4839-851f-bb12f8c07be4',
    'asset_name': 'win-vuln-dc',
    'hostname': 'win-vuln-dc',
    'ip_address': '172.26.x.x',
    'aes': 948,
    'acr': 9,
    'asset_class': 'DEVICE',
    'asset_type': 'Domain Controller',
    'plugin_id': '253522',
    'plugin_name': 'Microsoft Edge (Chromium) < 139.0.3405.111 (CVE-2025-9132)',
    'plugin_family': 'Windows',
    'severity': 'Critical',
    'vpr_score': 6.7,
    'cve_id': 'CVE-2025-9132',
    'first_seen': '2026-06-20 14:23:00',
    'impact_description': 'This Domain Controller has the highest Asset Exposure Score (948) in your environment. As a Domain Controller, it controls authentication and authorization for all 10,875 assets. Compromise of this system would result in complete Active Directory takeover, affecting your entire infrastructure.',
    'remediation_step_1': 'Apply Microsoft security updates to win-vuln-dc immediately',
    'remediation_step_2': 'Monitor Domain Controller logs for signs of exploitation or unusual authentication activity',
    'remediation_step_3': 'Implement enhanced monitoring and network segmentation for this critical asset'
}

print(f"[2/3] Crown Jewel Asset Identified:")
print(f"      Asset: {crown_jewel['asset_name']}")
print(f"      AES Score: {crown_jewel['aes']}/1000 (CRITICAL)")
print(f"      Type: {crown_jewel['asset_type']}")
print(f"      Vulnerability: {crown_jewel['plugin_name']}")
print()

print("[3/3] Sending crown jewel alert email...")

try:
    # Connect to SMTP
    server = smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=15)
    server.starttls()
    server.login(SMTP_USERNAME, SMTP_PASSWORD)
    
    # Read HTML template
    template_path = os.path.expanduser('~/.tenable-alerts/templates/crown_jewel_alert.html')
    with open(template_path, 'r') as f:
        html_template = f.read()
    
    # Replace template variables
    html_body = html_template
    for key, value in crown_jewel.items():
        html_body = html_body.replace('{{' + key + '}}', str(value))
    
    # Add metadata
    html_body = html_body.replace('{{rule_name}}', 'Crown Jewel Critical (Test)')
    html_body = html_body.replace('{{sent_at}}', datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
    html_body = html_body.replace('{{tenable_url}}', 'https://cloud.tenable.com')
    
    # Create plain text version
    text_body = f"""
URGENT: Critical Vulnerability on Crown Jewel Asset

Asset: {crown_jewel['asset_name']}
AES Score: {crown_jewel['aes']}/1000 (CRITICAL)
Asset Type: {crown_jewel['asset_type']}

Vulnerability Details:
  Plugin ID: {crown_jewel['plugin_id']}
  Name: {crown_jewel['plugin_name']}
  Severity: {crown_jewel['severity']}
  CVE: {crown_jewel['cve_id']}
  VPR Score: {crown_jewel['vpr_score']}/10.0

Impact:
{crown_jewel['impact_description']}

Required Actions:
1. {crown_jewel['remediation_step_1']}
2. {crown_jewel['remediation_step_2']}
3. {crown_jewel['remediation_step_3']}

View in Tenable: https://cloud.tenable.com/vm/#/explore/assets/{crown_jewel['plugin_id']}

---
Tenable Exposure Alert Notifier
Rule: Crown Jewel Critical (Test)
Sent: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""
    
    # Create email message
    msg = MIMEMultipart('alternative')
    msg['From'] = SMTP_FROM
    msg['To'] = SMTP_TO
    msg['Subject'] = f"⚠️ URGENT: Critical Vulnerability on Crown Jewel {crown_jewel['asset_name']}"
    msg['Date'] = formatdate(localtime=True)
    msg['Message-ID'] = make_msgid()
    
    msg.attach(MIMEText(text_body, 'plain'))
    msg.attach(MIMEText(html_body, 'html'))
    
    # Send
    server.send_message(msg)
    server.quit()
    
    print("      ✓ Alert email sent successfully")
    print()
    
    print("="*70)
    print("✅ TEST COMPLETE - Crown Jewel Alert Sent")
    print("="*70)
    print()
    print(f"Alert sent to: {SMTP_TO}")
    print()
    print("Email Details:")
    print(f"  Subject: ⚠️ URGENT: Critical Vulnerability on Crown Jewel {crown_jewel['asset_name']}")
    print(f"  Asset: {crown_jewel['asset_name']} (AES: {crown_jewel['aes']})")
    print(f"  Vulnerability: {crown_jewel['plugin_name']}")
    print(f"  Severity: Critical")
    print()
    print("Check your inbox - the email should arrive within 1-2 minutes.")
    print()
    print("The email includes:")
    print("  👑 Crown Jewel banner (yellow highlight)")
    print("  📊 Metric cards (Asset name, AES score, ACR, Severity)")
    print("  🎯 Business impact assessment")
    print("  🔧 Prioritized remediation timeline (4 hrs, 24 hrs, 48 hrs, 1 week)")
    print("  📋 Change management checklist")
    print("  🔗 Direct links to Tenable dashboards")
    print()
    print("This is a TEST using real data from your environment.")
    print("In production, the agent would:")
    print("  - Automatically detect new critical vulnerabilities")
    print("  - Evaluate all enabled rules")
    print("  - Send alerts only when conditions match")
    print("  - Track notifications to prevent duplicate emails")
    print()

except FileNotFoundError:
    print("      ❌ Error: Template file not found")
    print(f"         Expected: {template_path}")
    sys.exit(1)
except Exception as e:
    print(f"      ❌ Error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

