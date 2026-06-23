#!/usr/bin/env python3
"""
SMTP Connection Test for Tenable Exposure Alert Notifier
Tests Gmail SMTPS connectivity with TLS/SSL encryption
"""

import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.utils import formatdate, make_msgid
from datetime import datetime
import sys
import os
import getpass

def test_smtp_gmail():
    """Test Gmail SMTP connection with TLS/SSL"""

    print("="*70)
    print("Tenable Exposure Alert Notifier - SMTP Connection Test")
    print("="*70)
    print()

    # Get SMTP credentials
    print("Gmail SMTP Configuration")
    print("-" * 40)

    # Check for environment variables first
    smtp_username = os.environ.get('SMTP_USERNAME')
    smtp_password = os.environ.get('SMTP_PASSWORD')

    if not smtp_username:
        smtp_username = input("Gmail Address: ").strip()
        if not smtp_username:
            smtp_username = "dpickens@tenable.com"
            print(f"Using default: {smtp_username}")
    else:
        print(f"Using SMTP_USERNAME from environment: {smtp_username}")

    if not smtp_password:
        print("\nGmail App Password (16 characters):")
        print("Generate at: https://myaccount.google.com/apppasswords")
        smtp_password = getpass.getpass("App Password: ").strip().replace(' ', '')

        if not smtp_password:
            print("\n❌ Error: App Password is required")
            print("\nTo generate a Gmail App Password:")
            print("1. Go to: https://myaccount.google.com/apppasswords")
            print("2. Select 'Mail' and 'Other (Custom name)'")
            print("3. Name it 'Tenable Alerts'")
            print("4. Copy the 16-character password")
            print("5. Run this script again")
            sys.exit(1)
    else:
        masked = smtp_password[:2] + '*' * (len(smtp_password) - 4) + smtp_password[-2:]
        print(f"Using SMTP_PASSWORD from environment: {masked}")

    recipient = "dpickens@tenable.com"

    print()
    print("SMTP Settings:")
    print(f"  Host: smtp.gmail.com")
    print(f"  Port: 465 (SSL/TLS)")
    print(f"  From: {smtp_username}")
    print(f"  To: {recipient}")
    print()

    # Test 1: Connection Test
    print("[1/3] Testing SMTP connection...")
    try:
        context = ssl.create_default_context()
        server = smtplib.SMTP_SSL('smtp.gmail.com', 465, context=context, timeout=10)
        print("    ✓ Connection established (SSL/TLS)")
    except Exception as e:
        print(f"    ❌ Connection failed: {e}")
        print("\nTroubleshooting:")
        print("  - Check your internet connection")
        print("  - Verify firewall allows outbound port 465")
        print("  - Try port 587 with STARTTLS instead")
        sys.exit(1)

    # Test 2: Authentication Test
    print("[2/3] Testing SMTP authentication...")
    try:
        server.login(smtp_username, smtp_password)
        print("    ✓ Authentication successful")
    except smtplib.SMTPAuthenticationError:
        print("    ❌ Authentication failed")
        print("\nPossible causes:")
        print("  - Incorrect App Password")
        print("  - Using regular Gmail password instead of App Password")
        print("  - App Password not generated yet")
        print("\nGenerate App Password at:")
        print("https://myaccount.google.com/apppasswords")
        server.quit()
        sys.exit(1)
    except Exception as e:
        print(f"    ❌ Authentication error: {e}")
        server.quit()
        sys.exit(1)

    # Test 3: Send Test Email
    print("[3/3] Sending test email...")
    try:
        # Create test email
        msg = MIMEMultipart('alternative')
        msg['From'] = smtp_username
        msg['To'] = recipient
        msg['Subject'] = "✅ Tenable Alert Notifier - SMTP Test Successful"
        msg['Date'] = formatdate(localtime=True)
        msg['Message-ID'] = make_msgid()

        # Plain text version
        text_body = f"""
Tenable Exposure Alert Notifier - SMTP Test

SUCCESS! Your email configuration is working correctly.

Test Details:
  SMTP Server: smtp.gmail.com:465 (SSL/TLS)
  From: {smtp_username}
  To: {recipient}
  Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

Next Steps:
1. Update ~/.tenable-alerts/rules.yaml with your email addresses
2. Enable the notification rules you want to use
3. Run the Exposure Alert Notifier agent

Your secure email notification system is ready!

---
Tenable Exposure Alert Notifier
Automated Security Notification System
"""

        # HTML version
        html_body = f"""
<!DOCTYPE html>
<html>
<head>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Arial, sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 600px;
            margin: 0 auto;
        }}
        .header {{
            background: linear-gradient(135deg, #4caf50 0%, #66bb6a 100%);
            color: white;
            padding: 30px 20px;
            text-align: center;
            border-radius: 8px 8px 0 0;
        }}
        .header h1 {{
            margin: 0;
            font-size: 24px;
        }}
        .content {{
            padding: 30px 20px;
            background: #ffffff;
            border: 1px solid #e0e0e0;
            border-top: none;
            border-radius: 0 0 8px 8px;
        }}
        .success-box {{
            background: #e8f5e9;
            border-left: 4px solid #4caf50;
            padding: 15px;
            margin: 20px 0;
            border-radius: 4px;
        }}
        .info-box {{
            background: #f5f5f5;
            padding: 15px;
            margin: 20px 0;
            border-radius: 4px;
            font-family: 'Courier New', monospace;
            font-size: 13px;
        }}
        .next-steps {{
            background: #e3f2fd;
            border-left: 4px solid #1976d2;
            padding: 15px;
            margin: 20px 0;
            border-radius: 4px;
        }}
        .next-steps h3 {{
            margin-top: 0;
            color: #1976d2;
        }}
        .next-steps ol {{
            margin: 10px 0;
            padding-left: 25px;
        }}
        .next-steps li {{
            margin: 8px 0;
        }}
        .footer {{
            text-align: center;
            padding: 20px;
            font-size: 12px;
            color: #999;
            border-top: 1px solid #e0e0e0;
            margin-top: 30px;
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>✅ SMTP Test Successful!</h1>
        <p style="margin: 10px 0 0 0;">Your email notification system is working</p>
    </div>
    <div class="content">
        <div class="success-box">
            <strong>✓ SMTP Connection Verified</strong><br>
            Your Tenable Exposure Alert Notifier can now send secure, encrypted email notifications.
        </div>

        <h3>Test Details</h3>
        <div class="info-box">
SMTP Server: smtp.gmail.com:465<br>
Encryption: SSL/TLS ✓<br>
Authentication: Successful ✓<br>
From: {smtp_username}<br>
To: {recipient}<br>
Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S %Z')}
        </div>

        <div class="next-steps">
            <h3>🚀 Next Steps</h3>
            <ol>
                <li>Update <code>~/.tenable-alerts/rules.yaml</code> with your email addresses</li>
                <li>Enable the notification rules you want to use (CISA KEV, Crown Jewel, etc.)</li>
                <li>Run the Exposure Alert Notifier agent to start monitoring</li>
                <li>Notifications will be sent automatically when rules match Tenable findings</li>
            </ol>
        </div>

        <p style="margin-top: 30px; text-align: center;">
            <strong>Your secure email notification system is ready!</strong>
        </p>
    </div>
    <div class="footer">
        Tenable Exposure Alert Notifier<br>
        Automated Security Notification System
    </div>
</body>
</html>
"""

        # Attach both versions
        msg.attach(MIMEText(text_body, 'plain', 'utf-8'))
        msg.attach(MIMEText(html_body, 'html', 'utf-8'))

        # Send email
        server.send_message(msg)
        print("    ✓ Test email sent successfully")

    except Exception as e:
        print(f"    ❌ Failed to send email: {e}")
        server.quit()
        sys.exit(1)

    # Clean up
    server.quit()

    # Success summary
    print()
    print("="*70)
    print("✅ SMTP TEST SUCCESSFUL!")
    print("="*70)
    print()
    print(f"A test email has been sent to: {recipient}")
    print()
    print("Check your inbox for the test email. It should arrive within 1-2 minutes.")
    print()
    print("If you don't see it:")
    print("  1. Check your Spam/Junk folder")
    print("  2. Search for 'Tenable Alert Notifier'")
    print("  3. Add the sender to your contacts to prevent future emails from going to spam")
    print()
    print("Next Steps:")
    print("  1. Update ~/.tenable-alerts/rules.yaml with recipient email addresses")
    print("  2. Enable the rules you want to use")
    print("  3. Run the Exposure Alert Notifier agent")
    print()
    print("Your email notification system is now configured and ready!")
    print()

    # Save credentials hint
    print("💡 TIP: To avoid entering credentials each time, set environment variables:")
    print()
    print("    export SMTP_USERNAME=\"" + smtp_username + "\"")
    print("    export SMTP_PASSWORD=\"your-app-password\"")
    print()
    print("Add these to your ~/.bashrc or ~/.zshrc for persistence.")
    print()

if __name__ == "__main__":
    try:
        test_smtp_gmail()
    except KeyboardInterrupt:
        print("\n\n❌ Test cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
