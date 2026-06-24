# Tenable Exposure Alert Notifier - Configuration

**Email notification agent for Tenable VM with fully customizable alert rules, SMTPS security, and professional HTML templates**

## 🚀 New User? Start Here

**[→ Installation & Usage Guide (INSTALL.md)](INSTALL.md)** - Complete walkthrough for installing and running this agent in Claude Code

Already installed? Continue with Quick Start below.

---

## 📁 Files

- **`rules.yaml`** - Notification rules defining when alerts are sent
- **`test_smtp.py`** - SMTP connection test script
- **`templates/`** - HTML email templates
- **`notification_history.json`** - Sent notification tracking (created automatically)
- **`last_state.json`** - Previous state for change detection (created automatically)

## 🚀 Quick Start

### Step 1: Generate Gmail App Password

1. Go to: https://myaccount.google.com/apppasswords
2. Select **"Mail"** and **"Other (Custom name)"**
3. Name it: **"Tenable Alerts"**
4. Click **"Generate"**
5. Copy the 16-character password (format: `xxxx xxxx xxxx xxxx`)

**Important:** Use the App Password, NOT your regular Gmail password!

### Step 2: Test SMTP Connection

Run the test script:

```bash
python3 ~/.tenable-alerts/test_smtp.py
```

You'll be prompted for:
- Gmail address (default: dpickens@tenable.com)
- App Password (paste the 16-character password)

**Expected Result:** Test email sent to dpickens@tenable.com within 1-2 minutes

### Step 3: Configure Notification Rules

Edit `rules.yaml` to customize recipients:

```bash
nano ~/.tenable-alerts/rules.yaml
```

Update email addresses in each rule:
```yaml
recipients: ["dpickens@tenable.com"]  # Change to your actual emails
```

### Step 4: Enable Rules

By default, most rules are enabled except the test rule. To enable/disable:

```yaml
- name: "Rule Name"
  enabled: true   # true = enabled, false = disabled
```

### Step 5: Run the Notifier

Open Claude Code and use natural language:

```
Run the Exposure Alert Notifier
```

**Or be more specific:**
```
Use the exposure-alert-notifier agent to check for critical vulnerabilities 
and send alerts based on my notification rules
```

> **Note**: You interact with the agent using natural language in Claude Code. Claude Code automatically handles the agent invocation - you don't need to type any JavaScript code yourself.

The agent will:
1. Connect to Tenable
2. Retrieve vulnerability data
3. Evaluate rules
4. Send emails for matching conditions
5. Track notifications to prevent spam

## 📧 Email Templates

Located in `templates/` directory:

- **`test_alert.html`** - Simple test email
- **`cisa_kev_alert.html`** - CISA Known Exploited Vulnerabilities
- **`crown_jewel_alert.html`** - High-value assets (AES > 900)

You can create custom templates by copying these and modifying the HTML.

## 🎯 Notification Rules Included

1. **CISA KEV Detected** (Critical) - Actively exploited vulnerabilities
2. **Crown Jewel Critical** (Critical) - AES > 900 with critical vulns
3. **Infrastructure Critical** (Critical) - DC/Exchange vulnerabilities
4. **Production Critical** (High) - Production asset vulnerabilities
5. **Top 10 Riskiest** (High) - High AES assets with new findings
6. **Database Server Critical** (High) - SQL/MySQL/Postgres vulnerabilities
7. **Web Application Critical** (High) - Internet-facing app vulnerabilities
8. **Test Notification** (Low) - Disabled by default, enable for testing

## ⚙️ Environment Variables (Optional)

To avoid entering credentials each time:

```bash
# Add to ~/.bashrc or ~/.zshrc
export SMTP_HOST="smtp.gmail.com"
export SMTP_PORT="465"
export SMTP_USE_SSL="true"
export SMTP_USERNAME="dpickens@tenable.com"
export SMTP_PASSWORD="your-16-char-app-password"
export SMTP_FROM="dpickens@tenable.com"
```

Reload shell:
```bash
source ~/.bashrc  # or ~/.zshrc
```

## 🔒 Security

- **SMTPS Only:** All emails sent via SSL/TLS encryption (port 465)
- **App Passwords:** Never use your regular Gmail password
- **Restricted Permissions:** Config files should be chmod 600
- **Rate Limiting:** Max 100 emails/day by default
- **Deduplication:** Won't re-alert on same finding within 1 hour

## 🐛 Troubleshooting

### "Authentication Failed"
- Ensure you're using an App Password, not your regular Gmail password
- Generate new App Password at: https://myaccount.google.com/apppasswords
- Remove spaces from App Password when pasting

### "Connection Refused"
- Check firewall allows outbound port 465
- Try: `telnet smtp.gmail.com 465`
- If blocked, try port 587 with STARTTLS instead

### "Emails Going to Spam"
- Add sender (dpickens@tenable.com) to your contacts
- Check Gmail's "Promotions" or "Updates" tabs
- Mark first email as "Not Spam"

### No Notifications Received
- Check that rules are enabled: `enabled: true`
- Verify rule conditions match your data
- Check `notification_history.json` to see if notifications were throttled
- Review agent output for rule evaluation results

## 📊 Monitoring

**View notification history:**
```bash
cat ~/.tenable-alerts/notification_history.json | jq
```

**Check recent notifications:**
```bash
tail -20 ~/.tenable-alerts/notification_history.json
```

**View current rules:**
```bash
cat ~/.tenable-alerts/rules.yaml
```

## 🔄 Regular Maintenance

**Weekly:**
- Review notification history for alert fatigue
- Adjust throttle settings if receiving too many emails

**Monthly:**
- Review rule effectiveness
- Update recipient lists as team changes
- Test SMTP connectivity

**Quarterly:**
- Rotate App Password
- Review and update rule conditions
- Clean up old notification history

## 📞 Support

- **Gmail App Passwords:** https://myaccount.google.com/apppasswords
- **Tenable API:** Check MCP Server is running or Direct API credentials are set
- **Agent Issues:** Run with verbose logging to see rule evaluation details

---

**Your secure email notification system is ready to monitor your Tenable environment!**
