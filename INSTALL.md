# Installation & Usage Guide

Complete guide for installing and invoking the Exposure Alert Notifier skill in Claude Code.

## What You Need

1. **Claude Code** - CLI, desktop app, or web interface at claude.ai/code
2. **Gmail account** with App Password for sending emails
3. **Tenable access** - Either MCP server configured or API credentials

## Installation

### Option 1: Install from Repository (Recommended)

If this skill is available in the claude-gsd repository:

```bash
# From Claude Code prompt
/install exposure-alert-notifier
```

The skill will be automatically installed to `~/.claude/skills/exposure-alert-notifier/`

### Option 2: Manual Installation

1. Clone or download this repository:
   ```bash
   git clone https://github.com/dpickenstenable/exposure-alert-notifier.git
   ```

2. Copy the entire skill directory into your Claude Code skills directory so that `~/.claude/skills/exposure-alert-notifier/SKILL.md` exists:
   ```bash
   mkdir -p ~/.claude/skills/exposure-alert-notifier
   cp exposure-alert-notifier/exposure-alert-notifier/* ~/.claude/skills/exposure-alert-notifier/
   ```

3. Set up configuration directory:
   ```bash
   mkdir -p ~/.tenable-alerts/templates
   cp exposure-alert-notifier/rules.yaml ~/.tenable-alerts/
   cp exposure-alert-notifier/templates/* ~/.tenable-alerts/templates/
   cp exposure-alert-notifier/test_smtp.py ~/.tenable-alerts/
   cp exposure-alert-notifier/test_one_alert.py ~/.tenable-alerts/
   ```

4. Verify installation:
   ```bash
   ls ~/.claude/skills/exposure-alert-notifier/SKILL.md
   ls ~/.tenable-alerts/rules.yaml
   ```

## Pre-Installation Setup

### Step 1: Configure Email (Gmail App Password)

**Generate Gmail App Password:**

1. Go to: https://myaccount.google.com/apppasswords
2. Select **"Mail"** and **"Other (Custom name)"**
3. Name it: **"Tenable Alerts"**
4. Click **"Generate"**
5. Copy the 16-character password (format: `xxxx xxxx xxxx xxxx`)

**Important:** You MUST use an App Password, not your regular Gmail password!

**Test your SMTP connection:**

```bash
python3 ~/.tenable-alerts/test_smtp.py
```

When prompted:
- Gmail address: `your-email@gmail.com`
- App Password: Paste the 16-character password (remove spaces)

**Expected result:** You should receive a test email within 1-2 minutes.

### Step 2: Configure Notification Rules

Edit the rules file to customize recipients:

```bash
nano ~/.tenable-alerts/rules.yaml
```

Update email addresses in each rule:
```yaml
recipients: ["your-email@company.com", "team@company.com"]
```

**Default rules included:**
- CISA KEV Detected (Critical priority)
- Crown Jewel Critical (AES > 900)
- Infrastructure Critical (Domain Controllers, Exchange)
- Production Critical
- Top 10 Riskiest Assets
- Database Server Critical
- Web Application Critical
- Test Notification (disabled by default)

Enable/disable rules by setting:
```yaml
enabled: true   # or false to disable
```

### Step 3: Configure Tenable Access

The skill needs access to your Tenable data. Choose one method:

#### Option A: Using Tenable MCP Server (Easiest for repeated use)

If you have Tenable MCP server configured in `~/.claude/config.json`, the skill will automatically use it.

Verify MCP connection:
```bash
# In Claude Code
Check if my Tenable MCP server is connected
```

#### Option B: Using Tenable API Credentials

The skill will prompt you for credentials if MCP is not available:
- Tenable Access Key
- Tenable Secret Key
- Tenable URL (e.g., https://cloud.tenable.com)

**To generate API keys:**
1. Login to Tenable.io → Settings → My Account → API Keys
2. Click "Generate API Key"
3. Name: "Exposure Alert Notifier"
4. Permissions: Read Scans, Read Assets, Read Vulnerabilities
5. Copy Access Key and Secret Key

## How to Invoke the Skill

The skill runs **inside Claude Code** conversations, invoked via `/exposure-alert-notifier` or natural language.

### Step 1: Start Claude Code

Open Claude Code in your preferred interface:
- **CLI**: Run `claude` in your terminal
- **Desktop**: Launch the Claude Code app
- **Web**: Visit claude.ai/code

### Step 2: Invoke the Skill

In the Claude Code conversation, invoke the skill via `/exposure-alert-notifier`, or use natural language:

```
/exposure-alert-notifier check for critical vulnerabilities
```

Or be more specific:

```
Use the exposure-alert-notifier skill to evaluate all notification rules 
and send alerts for any critical findings
```

### Using Opus Model for More Thorough Analysis

By default, the skill runs with the Sonnet model. For more comprehensive, thorough analysis, you can upgrade to the **Opus model with high effort**.

**When to use Opus:**
- Monitoring critical assets, high-value environments, CISA KEV alerts, crown jewel protection, executive visibility
- Need deeper analysis and more detailed recommendations
- Want exhaustive reports with step-by-step details
- Preparing for audits requiring comprehensive documentation
- First-time analysis of a new environment

**How to use Opus:**

In your Claude Code conversation, specify the model before invoking the skill:

```
Switch to Opus model

Then invoke the Exposure Alert Notifier with comprehensive rule evaluation
```

**Or use the direct command:**

```
/model opus

Invoke the Exposure Alert Notifier with comprehensive rule evaluation
```

**What changes with Opus + high effort:**
- ✅ More detailed analysis for each finding
- ✅ Deeper context about why issues matter
- ✅ More comprehensive recommendations
- ✅ Additional cross-references between related items
- ✅ More thorough validation steps
- ✅ Longer, more detailed reports (expect 2-3x length)

**Trade-offs:**
- ⏱️ Takes longer to complete (2-5x slower than Sonnet)
- 💰 Uses more tokens (higher cost)
- 📄 Generates longer reports (more to read)

**Recommendation:** Start with Sonnet for routine analysis, use Opus for quarterly deep-dives or audit preparation.

### What Happens When You Run It

1. **Connects to Tenable** - Via MCP server or API credentials
2. **Retrieves vulnerability data** - Pulls latest scan results and AES scores
3. **Evaluates rules** - Checks each enabled rule against current data
4. **Sends email alerts** - For rules that match conditions
5. **Tracks notifications** - Records sent alerts in `notification_history.json`
6. **Prevents spam** - Won't re-alert on same finding within throttle period

### Output Files

The skill creates/updates these files in `~/.tenable-alerts/`:

- **`notification_history.json`** - Log of all sent notifications
- **`last_state.json`** - Previous state for change detection
- **`*.log`** - Skill execution logs (optional)

## Complete Example Walkthrough

### Scenario: Daily morning vulnerability check

**Step 1**: Start Claude Code
```bash
claude
```

**Step 2**: Invoke the skill
```
Good morning! Please invoke the Exposure Alert Notifier to check 
for any critical vulnerabilities that appeared overnight.

Focus on:
- CISA KEV detections
- Crown jewel assets (AES > 900)
- Production environment criticals
```

**Step 3**: Skill execution (automatic)
- Connects to Tenable
- Evaluates 8 notification rules
- Identifies 2 matching conditions
- Sends 2 email alerts
- Returns summary

**Step 4**: Review results
```
Show me the notification history from today
```

**Step 5**: Check your email
- Open emails with rich HTML formatting
- Click through to Tenable for details
- Take action on critical findings

## Advanced Usage

### Custom Rule Evaluation

```
Invoke the Exposure Alert Notifier, but only evaluate the "CISA KEV" 
and "Crown Jewel" rules. Skip the others for now.
```

### Test Mode (No Emails Sent)

```
Invoke the Exposure Alert Notifier in test mode - evaluate all rules 
but don't actually send any emails. Just show me what would trigger.
```

### Specific Asset Groups

```
Invoke the Exposure Alert Notifier focusing only on assets tagged 
"production" with AES scores above 800.
```

### Custom Throttling

```
Invoke the Exposure Alert Notifier with a 24-hour throttle period 
to prevent duplicate alerts for the same findings.
```

## Scheduling Automated Runs

### Option 1: Using Claude Code Cron

Schedule daily checks:

```
Schedule the Exposure Alert Notifier to run every day at 8:00 AM
```

Claude Code will create a cron job that invokes the skill automatically.

### Option 2: System Cron

Add to your crontab:
```bash
# Run daily at 8 AM
0 8 * * * /usr/local/bin/claude -c "/exposure-alert-notifier" >> ~/.tenable-alerts/cron.log 2>&1
```

### Option 3: Manual Runs

Just invoke it whenever needed from Claude Code:
```
/exposure-alert-notifier
```

## Customizing Notification Rules

### Creating New Rules

See `CUSTOM_RULES_GUIDE.md` for detailed instructions.

Basic rule structure in `rules.yaml`:

```yaml
- name: "My Custom Rule"
  enabled: true
  priority: "high"
  throttle: "1h"
  recipients: ["me@company.com"]
  conditions:
    - field: "aes"
      operator: ">"
      value: 700
    - field: "severity"
      operator: "in"
      value: ["critical", "high"]
  template: "custom_alert.html"
```

### Creating Custom Email Templates

1. Copy an existing template:
   ```bash
   cp ~/.tenable-alerts/templates/cisa_kev_alert.html ~/.tenable-alerts/templates/my_alert.html
   ```

2. Edit the HTML:
   ```bash
   nano ~/.tenable-alerts/templates/my_alert.html
   ```

3. Reference in your rule:
   ```yaml
   template: "my_alert.html"
   ```

## Troubleshooting

### "Skill not found" or "Unknown skill"

**Problem**: The skill isn't installed correctly

**Solution**:
```bash
# Verify installation
ls -la ~/.claude/skills/exposure-alert-notifier/SKILL.md

# If missing, reinstall
git clone https://github.com/dpickenstenable/exposure-alert-notifier.git
mkdir -p ~/.claude/skills/exposure-alert-notifier
cp exposure-alert-notifier/exposure-alert-notifier/* ~/.claude/skills/exposure-alert-notifier/
```

### "SMTP Authentication Failed"

**Problem**: Wrong email credentials or not using App Password

**Solution**:
1. Generate new App Password at https://myaccount.google.com/apppasswords
2. Use the App Password, NOT your regular Gmail password
3. Remove spaces when pasting the password
4. Test connection: `python3 ~/.tenable-alerts/test_smtp.py`

### "Connection Refused" on port 465

**Problem**: Firewall blocking SMTP connections

**Solution**:
```bash
# Test connectivity
telnet smtp.gmail.com 465

# If blocked, check firewall rules
# Or try alternative: port 587 with STARTTLS
```

Edit `rules.yaml` to use port 587:
```yaml
smtp:
  host: "smtp.gmail.com"
  port: 587
  use_ssl: false
  use_starttls: true
```

### Emails Going to Spam

**Problem**: Gmail marking alerts as spam

**Solution**:
1. Add sender to your contacts
2. Check Gmail's "Promotions" or "Updates" tabs
3. Mark first email as "Not Spam"
4. Create Gmail filter to always inbox these emails

### No Notifications Received

**Problem**: Rules not triggering or emails not sending

**Solution**:
1. Check rules are enabled: `enabled: true` in `rules.yaml`
2. Verify rule conditions match your data
3. Check notification history:
   ```bash
   cat ~/.tenable-alerts/notification_history.json | jq
   ```
4. Look for throttling (same finding within throttle period)
5. Invoke the skill with verbose output to see rule evaluation

### "Tenable API Authentication Failed"

**Problem**: Invalid Tenable credentials

**Solution**:
1. Verify API keys are correct
2. Check keys haven't expired
3. Ensure keys have Read permissions
4. Test MCP connection if using MCP server

## Understanding Email Alerts

### Email Format

All alerts use professional HTML templates with:
- **Priority badge** (Critical/High/Medium/Low)
- **Finding summary** with key details
- **Asset information** with AES scores
- **Severity indicators** with color coding
- **Direct links** to Tenable console
- **Remediation guidance**
- **Timestamp** of detection

### Email Headers

- **From**: Your configured SMTP sender
- **To**: Recipients from rule configuration
- **Subject**: `[PRIORITY] Rule Name - Brief Description`
- **Reply-To**: Can be customized in rules

### Email Tracking

Each sent email is logged with:
- Timestamp
- Rule name
- Recipients
- Finding details
- Throttle expiry
- Delivery status

## Security & Privacy

### Credential Handling

- ✅ SMTP credentials requested interactively or from environment variables
- ✅ Tenable API keys used from MCP or prompted
- ✅ All credentials used only during execution, then cleared
- ✅ Never logged or persisted to disk (except encrypted MCP config)
- ✅ All API calls use HTTPS/TLS

### Email Security

- ✅ SMTPS encryption (SSL/TLS on port 465)
- ✅ Or STARTTLS on port 587
- ✅ App Passwords instead of real Gmail passwords
- ✅ Emails contain no credentials or API keys
- ✅ Links go to authenticated Tenable console

### Best Practices

- Use read-only Tenable API keys
- Create dedicated App Password for this skill
- Rotate credentials every 90 days
- Restrict `rules.yaml` permissions: `chmod 600 ~/.tenable-alerts/rules.yaml`
- Use allowlist for recipient email addresses
- Set rate limits to prevent email flooding

## Configuration Reference

### Environment Variables (Optional)

Set these to avoid entering credentials each time:

```bash
# Add to ~/.bashrc or ~/.zshrc
export SMTP_HOST="smtp.gmail.com"
export SMTP_PORT="465"
export SMTP_USE_SSL="true"
export SMTP_USERNAME="your-email@gmail.com"
export SMTP_PASSWORD="your-app-password"
export SMTP_FROM="your-email@gmail.com"

export TENABLE_ACCESS_KEY="your-access-key"
export TENABLE_SECRET_KEY="your-secret-key"
export TENABLE_URL="https://cloud.tenable.com"
```

Reload shell:
```bash
source ~/.bashrc  # or ~/.zshrc
```

### Files & Directories

```
~/.claude/skills/exposure-alert-notifier/
├── SKILL.md                          # Main skill definition

~/.tenable-alerts/
├── rules.yaml                        # Notification rules configuration
├── test_smtp.py                      # SMTP connection test script
├── test_one_alert.py                 # Single-alert test script
├── notification_history.json         # Sent notifications log (auto-created)
├── last_state.json                   # State tracking (auto-created)
└── templates/
    ├── test_alert.html              # Test email template
    ├── cisa_kev_alert.html          # CISA KEV alert template
    ├── crown_jewel_alert.html       # Crown jewel alert template
    └── ... (custom templates)
```

## Monitoring & Maintenance

### View Recent Notifications

```bash
# Last 20 notifications
tail -20 ~/.tenable-alerts/notification_history.json | jq

# Today's notifications
jq 'select(.timestamp | startswith("2024-06-24"))' ~/.tenable-alerts/notification_history.json
```

### Check Rule Effectiveness

```bash
# Count notifications per rule
jq -r '.rule_name' ~/.tenable-alerts/notification_history.json | sort | uniq -c
```

### Test SMTP Anytime

```bash
python3 ~/.tenable-alerts/test_smtp.py
```

### Update Rules

```bash
# Edit rules
nano ~/.tenable-alerts/rules.yaml

# Test changes without sending emails
# In Claude Code:
Invoke Exposure Alert Notifier in test mode to validate new rules
```

## Regular Maintenance Schedule

**Daily:**
- Review email alerts received
- Take action on critical findings

**Weekly:**
- Check notification history for patterns
- Adjust throttle settings if too many/few emails

**Monthly:**
- Review rule effectiveness
- Update recipient lists as team changes
- Test SMTP connectivity

**Quarterly:**
- Rotate SMTP App Password
- Rotate Tenable API keys
- Review and optimize rule conditions
- Clean up old notification history

## Getting Help

- **Full Documentation**: See `README.md`
- **Custom Rules Guide**: See `CUSTOM_RULES_GUIDE.md`
- **Quick Reference**: See `QUICK_REFERENCE.md`
- **Gmail App Passwords**: https://myaccount.google.com/apppasswords
- **Tenable API Docs**: https://developer.tenable.com/

## Tips for Best Results

✅ **DO**:
- Start with default rules and customize later
- Test SMTP connection before first run
- Use App Passwords, never regular Gmail passwords
- Set up environment variables for automation
- Monitor notification history for alert fatigue
- Adjust throttle periods based on your needs

❌ **DON'T**:
- Use your regular Gmail password (it won't work)
- Set throttle periods too short (causes spam)
- Ignore notification history (leads to alert fatigue)
- Skip testing SMTP connection first

---

**Ready to start?** 

1. Generate Gmail App Password
2. Test SMTP: `python3 ~/.tenable-alerts/test_smtp.py`
3. Open Claude Code and invoke: `/exposure-alert-notifier`

The skill will handle the rest!
