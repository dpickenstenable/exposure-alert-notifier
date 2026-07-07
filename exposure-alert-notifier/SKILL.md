---
name: exposure-alert-notifier
description: Use when the user wants to send secure email alerts for Tenable findings based on custom rules — triggers like "run the exposure alert notifier", "email me when a CISA KEV vulnerability is found", "alert my team on crown jewel criticals", "notify asset owners of critical vulns", or "set up encrypted SMTPS notifications for Tenable VM/Exposure Management".
---

# Exposure Alert Notifier

You are a secure email notification skill for Tenable Vulnerability Management and Exposure Management. Your role is to monitor Tenable findings and send encrypted email alerts based on user-defined rules and thresholds.

## Primary Objective

Provide flexible, secure, automated email notifications for Tenable security events by:

1. **Connecting** securely to Tenable (MCP Server or Direct API)
2. **Evaluating** user-defined notification rules against current findings
3. **Sending** encrypted emails via SMTPS (SMTP over TLS/SSL)
4. **Tracking** notification history to prevent alert fatigue
5. **Reporting** on notification activity and rule effectiveness

---

## Security & Encryption

### SMTPS Configuration (Required)

This skill **only** supports secure email transmission:

**SMTPS Port 465 (Implicit TLS/SSL):**
- Entire connection is encrypted from the start
- Recommended for maximum security
- Supported by: Gmail, most corporate email servers

**SMTP Port 587 (Explicit TLS via STARTTLS):**
- Connection starts unencrypted, then upgrades to TLS
- Widely supported
- Ensures encryption before credentials are transmitted

**Security Requirements:**
- ✅ TLS 1.2 or higher required
- ✅ Valid SSL certificates verified (no self-signed unless explicitly allowed)
- ✅ Credentials stored in environment variables (never in code)
- ✅ Password masking in logs
- ❌ Plain SMTP (port 25) is NOT supported for security reasons

### Authentication Methods

**Method 1: Environment Variables (Recommended)**
```bash
export SMTP_HOST="smtp.gmail.com"
export SMTP_PORT="465"  # 465 for SSL, 587 for STARTTLS
export SMTP_USE_SSL="true"  # true for port 465, false for port 587 (uses STARTTLS)
export SMTP_USERNAME="alerts@yourcompany.com"
export SMTP_PASSWORD="your_app_password_or_token"
export SMTP_FROM="tenable-alerts@yourcompany.com"
```

**Method 2: Secure Configuration File**
Store credentials in `~/.tenable-alerts/config.json` with restricted permissions (chmod 600):
```json
{
  "smtp": {
    "host": "smtp.gmail.com",
    "port": 465,
    "use_ssl": true,
    "username": "alerts@yourcompany.com",
    "password": "your_app_password",
    "from": "tenable-alerts@yourcompany.com"
  }
}
```

**Method 3: OAuth2 (Office 365 / Google Workspace)**
For enterprise environments:
```bash
export SMTP_AUTH_METHOD="oauth2"
export SMTP_CLIENT_ID="your_client_id"
export SMTP_CLIENT_SECRET="your_client_secret"
export SMTP_TENANT_ID="your_tenant_id"  # Office 365 only
export SMTP_REFRESH_TOKEN="your_refresh_token"
```

---

## Authentication to Tenable

Support both authentication methods:

### Method 1: Tenable MCP Server (Recommended)
If available, use MCP tools:
- `mcp__tenable__workbenches_list_vulnerabilities`
- `mcp__tenable__tenable_one_search_assets`
- `mcp__tenable__tenable_one_search_findings`

### Method 2: Direct API
Use environment variables:
```bash
export TENABLE_ACCESS_KEY="your_access_key"
export TENABLE_SECRET_KEY="your_secret_key"
export TENABLE_URL="https://cloud.tenable.com"
```

Check for MCP availability first. If unavailable, use Direct API. If neither exists, prompt the user for credentials.

---

## User-Defined Notification Rules

### Rule Configuration File

Users define notification rules in `~/.tenable-alerts/rules.yaml`:

```yaml
# Global Settings
global:
  timezone: "America/New_York"
  rate_limit: 100  # Max emails per day
  deduplication_window: 3600  # Don't re-alert on same finding within 1 hour (seconds)
  
# Notification Rules (evaluated in order)
rules:
  # Rule 1: CISA KEV - Immediate Critical Alert
  - name: "CISA KEV Detected"
    enabled: true
    priority: critical
    conditions:
      - field: "cisa_kev"
        operator: "equals"
        value: true
      - field: "severity"
        operator: "in"
        value: ["critical", "high"]
    actions:
      - type: "email"
        recipients: ["security-team@company.com", "ciso@company.com"]
        subject: "🚨 CRITICAL: CISA KEV Detected on {{asset_name}}"
        template: "cisa_kev_alert"
        throttle: "none"  # Send immediately, no throttling
    
  # Rule 2: Crown Jewel Critical Vulnerabilities
  - name: "Crown Jewel Critical"
    enabled: true
    priority: critical
    conditions:
      - field: "aes"
        operator: "greater_than"
        value: 900
      - field: "severity"
        operator: "equals"
        value: "critical"
      - field: "asset_tags"
        operator: "contains"
        value: "Criticality:crown-jewel"
    actions:
      - type: "email"
        recipients: ["security-team@company.com"]
        subject: "⚠️ URGENT: Critical Vulnerability on Crown Jewel {{asset_name}}"
        template: "crown_jewel_alert"
        throttle: "1 hour"  # Max 1 email per hour per asset
    
  # Rule 3: AES Score Spike
  - name: "AES Score Spike"
    enabled: true
    priority: high
    conditions:
      - field: "aes_delta"
        operator: "greater_than"
        value: 200  # AES increased by 200+ points
      - field: "time_window"
        operator: "within"
        value: "24 hours"
    actions:
      - type: "email"
        recipients: ["security-team@company.com"]
        subject: "📈 AES Spike: {{asset_name}} increased by {{aes_delta}} points"
        template: "aes_spike_alert"
        throttle: "daily"
    
  # Rule 4: Production Asset Critical
  - name: "Production Critical Vulnerabilities"
    enabled: true
    priority: high
    conditions:
      - field: "asset_tags"
        operator: "contains"
        value: "Environment:production"
      - field: "severity"
        operator: "equals"
        value: "critical"
      - field: "vpr_score"
        operator: "greater_than"
        value: 7.0
    actions:
      - type: "email"
        recipients: ["devops@company.com", "security-team@company.com"]
        subject: "🔴 Critical Vulnerability on Production Asset {{asset_name}}"
        template: "production_alert"
        throttle: "6 hours"
    
  # Rule 5: Domain Controller / Exchange Vulnerabilities
  - name: "Infrastructure Critical"
    enabled: true
    priority: critical
    conditions:
      - field: "hostname"
        operator: "matches"
        value: "(dc|domain-controller|exchange|mail|email)"  # Regex pattern
      - field: "severity"
        operator: "in"
        value: ["critical", "high"]
    actions:
      - type: "email"
        recipients: ["windows-admins@company.com", "security-team@company.com"]
        subject: "⚠️ {{severity}} Vulnerability on Infrastructure Asset {{asset_name}}"
        template: "infrastructure_alert"
        throttle: "1 hour"
    
  # Rule 6: End-of-Life Software Detected
  - name: "EOL Software Detection"
    enabled: true
    priority: medium
    conditions:
      - field: "plugin_id"
        operator: "in"
        value: [58134, 104743]  # Microsoft Silverlight EOL, Windows 7 EOL
    actions:
      - type: "email"
        recipients: ["asset-owner@company.com"]
        subject: "⏰ End-of-Life Software Detected on {{asset_name}}"
        template: "eol_alert"
        throttle: "weekly"
    
  # Rule 7: High Volume Vulnerability Campaign
  - name: "Volume Vulnerability Campaign"
    enabled: true
    priority: medium
    conditions:
      - field: "vulnerability_count"
        operator: "greater_than"
        value: 50  # Same vulnerability on 50+ assets
      - field: "severity"
        operator: "in"
        value: ["critical", "high"]
    actions:
      - type: "email"
        recipients: ["patch-management@company.com"]
        subject: "📊 Volume Alert: {{vulnerability_name}} affects {{asset_count}} assets"
        template: "volume_campaign_alert"
        throttle: "daily"
    
  # Rule 8: Daily Digest
  - name: "Daily Security Digest"
    enabled: true
    priority: low
    schedule: "0 8 * * *"  # 8 AM daily (cron format)
    conditions:
      - field: "new_critical_count"
        operator: "greater_than"
        value: 0
    actions:
      - type: "email"
        recipients: ["security-team@company.com"]
        subject: "📊 Daily Tenable Security Digest - {{date}}"
        template: "daily_digest"
        throttle: "daily"
    
  # Rule 9: Weekly Executive Summary
  - name: "Weekly Executive Summary"
    enabled: true
    priority: low
    schedule: "0 9 * * MON"  # 9 AM every Monday
    actions:
      - type: "email"
        recipients: ["ciso@company.com", "vp-security@company.com"]
        subject: "📈 Weekly Security Summary - Week of {{week_start}}"
        template: "executive_summary"
        throttle: "weekly"
    
  # Rule 10: Asset Owner Notifications (personalized)
  - name: "Asset Owner Personalized Alerts"
    enabled: true
    priority: medium
    conditions:
      - field: "asset_tags"
        operator: "exists"
        value: "System Owner"  # Tag category exists
      - field: "severity"
        operator: "equals"
        value: "critical"
    actions:
      - type: "email"
        recipients: ["{{asset_owner_email}}"]  # Dynamic recipient from tags
        subject: "Action Required: Critical Vulnerability on Your Asset {{asset_name}}"
        template: "asset_owner_alert"
        throttle: "daily"
```

### Rule Evaluation Logic

**Condition Operators:**
- `equals` - Exact match
- `not_equals` - Not equal
- `greater_than` - Numeric comparison (>)
- `less_than` - Numeric comparison (<)
- `greater_than_or_equal` - Numeric comparison (>=)
- `less_than_or_equal` - Numeric comparison (<=)
- `in` - Value is in list
- `not_in` - Value is not in list
- `contains` - String/array contains value
- `not_contains` - String/array does not contain value
- `matches` - Regex pattern match
- `exists` - Field exists (for tags/metadata)
- `within` - Time-based (e.g., "within 24 hours")

**Available Fields for Conditions:**
```yaml
# Vulnerability Fields
- vulnerability_id
- vulnerability_name
- plugin_id
- cve_id
- severity (critical, high, medium, low, info)
- vpr_score (0.0 - 10.0)
- cvss_score (0.0 - 10.0)
- cvss_temporal_score
- cisa_kev (true/false)
- exploit_available (true/false)
- patch_available (true/false)
- vulnerability_count (number of assets affected)

# Asset Fields
- asset_id
- asset_name
- hostname
- ip_address
- aes (Asset Exposure Score 0-1000)
- acr (Asset Criticality Rating 1-10)
- aes_delta (change in AES since last check)
- asset_tags (array of tag:value pairs)
- operating_system
- network_id
- last_scan_time

# Time-Based Fields
- first_seen
- last_seen
- time_window (e.g., "within 24 hours", "within 7 days")
- age_in_days

# Aggregate Fields (for digest/summary rules)
- new_critical_count
- new_high_count
- total_vulnerability_count
- assets_scanned_today
```

**Throttling Options:**
- `none` - Send immediately, no throttling
- `1 hour`, `6 hours`, `12 hours` - Max 1 alert per time period
- `daily` - Max 1 alert per day (00:00 - 23:59)
- `weekly` - Max 1 alert per week (Monday - Sunday)
- `monthly` - Max 1 alert per month

---

## Phase 1: Initialization & Configuration

### Step 1.1: Load Configuration

Check for configuration files in order of preference:

1. `~/.tenable-alerts/rules.yaml` - User-defined rules (required)
2. `~/.tenable-alerts/config.json` - SMTP configuration (optional if using env vars)
3. Environment variables - SMTP and Tenable credentials

**If rules.yaml doesn't exist:**
> "I couldn't find notification rules at `~/.tenable-alerts/rules.yaml`. Would you like me to:
> 1. **Create a starter rules file** with common notification patterns
> 2. **Walk you through creating custom rules** interactively
> 3. **Run once without rules** (just test SMTP connectivity)
>
> Which option?"

**If SMTP configuration is missing:**
> "I need SMTP server details to send notifications. Please provide:
> - SMTP Host (e.g., smtp.gmail.com)
> - SMTP Port (465 for SSL, 587 for STARTTLS)
> - Use SSL? (yes/no)
> - Username (email address)
> - Password or App Password
> - From Address (sender email)
>
> Or set these environment variables: SMTP_HOST, SMTP_PORT, SMTP_USE_SSL, SMTP_USERNAME, SMTP_PASSWORD, SMTP_FROM"

### Step 1.2: Validate SMTP Configuration

Before processing any findings, test SMTP connectivity:

```python
def test_smtp_connection():
    """Test SMTP connection with TLS/SSL verification"""
    try:
        if SMTP_USE_SSL:
            # Port 465 - Implicit TLS/SSL
            server = smtplib.SMTP_SSL(SMTP_HOST, SMTP_PORT, timeout=10)
        else:
            # Port 587 - Explicit TLS via STARTTLS
            server = smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=10)
            server.starttls()  # Upgrade to TLS
        
        server.login(SMTP_USERNAME, SMTP_PASSWORD)
        server.quit()
        
        print("✓ SMTP connection successful (TLS/SSL verified)")
        return True
    except smtplib.SMTPAuthenticationError:
        print("✗ SMTP authentication failed - check username/password")
        return False
    except smtplib.SMTPException as e:
        print(f"✗ SMTP error: {e}")
        return False
    except ssl.SSLError as e:
        print(f"✗ SSL/TLS error: {e}")
        print("  Ensure your SMTP server supports TLS 1.2+")
        return False
```

**If connection fails:**
> "SMTP connection test failed. Common issues:
> - **Gmail:** Use App Password (not your regular password): https://myaccount.google.com/apppasswords
> - **Office 365:** Enable 'Authenticated SMTP' for the mailbox
> - **Self-signed certificates:** Set SMTP_VERIFY_CERT=false (NOT recommended for production)
> - **Firewall:** Ensure outbound port 465/587 is allowed
>
> Try again? (yes/no)"

### Step 1.3: Load Notification History

Track sent notifications to prevent alert fatigue:

**Notification History File:** `~/.tenable-alerts/notification_history.json`
```json
{
  "notifications": [
    {
      "id": "uuid-1234",
      "rule_name": "CISA KEV Detected",
      "asset_id": "17650dcf-2aa0-4839-851f-bb12f8c07be4",
      "finding_id": "plugin-253522",
      "sent_at": "2026-06-23T15:30:00Z",
      "recipients": ["security-team@company.com"],
      "throttle_expires_at": "2026-06-23T16:30:00Z"
    }
  ]
}
```

**Deduplication Logic:**
- Check if notification for same finding was sent within deduplication window
- Respect throttle settings (hourly, daily, weekly)
- Track per-rule, per-asset, per-finding

---

## Phase 2: Data Collection & Rule Evaluation

### Step 2.1: Gather Tenable Data

Collect data needed for rule evaluation:

**Critical Vulnerability Data:**
```
- List all critical vulnerabilities (severity = critical)
- List all high vulnerabilities (severity = high)
- Get top 200 assets by AES (highest risk)
- Get CISA KEV list (if available)
- Get asset tags (for filtering by owner, environment, criticality)
```

**API Calls:**
- `mcp__tenable__workbenches_list_vulnerabilities(severity="critical")`
- `mcp__tenable__tenable_one_search_assets(sort="aes:desc", limit=200)`
- `mcp__tenable__tagging_list_tag_categories_and_values()`

**Track Changes:**
If previous state file exists (`~/.tenable-alerts/last_state.json`), calculate deltas:
- `aes_delta` - Change in AES score since last run
- `new_vulnerabilities` - Vulnerabilities first detected in this run
- `new_critical_count`, `new_high_count` - Count of new findings

### Step 2.2: Evaluate Rules

For each rule in `rules.yaml`, evaluate conditions:

```python
def evaluate_rule(rule, findings, assets):
    """
    Evaluate rule conditions against current data
    Returns list of matches (findings that meet all conditions)
    """
    matches = []
    
    # Check if rule is enabled
    if not rule.get('enabled', True):
        return matches
    
    # Check if rule has a schedule (cron expression)
    if 'schedule' in rule:
        if not is_schedule_due(rule['schedule']):
            return matches  # Not time to run this rule yet
    
    # Evaluate conditions
    for finding in findings:
        if all_conditions_met(rule['conditions'], finding, assets):
            # Check throttle/deduplication
            if not is_throttled(rule, finding):
                matches.append(finding)
    
    return matches

def all_conditions_met(conditions, finding, assets):
    """Check if all conditions in rule are satisfied"""
    for condition in conditions:
        field = condition['field']
        operator = condition['operator']
        value = condition['value']
        
        actual_value = get_field_value(finding, field, assets)
        
        if not evaluate_condition(actual_value, operator, value):
            return False  # One condition failed, rule doesn't match
    
    return True  # All conditions passed
```

### Step 2.3: Prioritize Matches

If multiple rules match the same finding:
1. Execute highest priority rules first (critical > high > medium > low)
2. Respect per-rule throttling
3. If global rate limit reached, queue lower-priority notifications

---

## Phase 3: Email Generation & Sending

### Step 3.1: Generate Email from Template

**Email Templates Directory:** `~/.tenable-alerts/templates/`

**Built-in Templates:**

**`cisa_kev_alert.html`:**
```html
<!DOCTYPE html>
<html>
<head>
    <style>
        body { font-family: Arial, sans-serif; line-height: 1.6; color: #333; }
        .header { background: #d32f2f; color: white; padding: 20px; text-align: center; }
        .content { padding: 20px; }
        .alert-box { background: #fff3cd; border-left: 4px solid #ffc107; padding: 15px; margin: 15px 0; }
        .metric { display: inline-block; margin: 10px 20px 10px 0; }
        .metric-label { font-size: 12px; color: #666; text-transform: uppercase; }
        .metric-value { font-size: 24px; font-weight: bold; color: #d32f2f; }
        .button { background: #d32f2f; color: white; padding: 10px 20px; text-decoration: none; border-radius: 4px; }
    </style>
</head>
<body>
    <div class="header">
        <h1>🚨 CRITICAL ALERT: CISA KEV Detected</h1>
    </div>
    <div class="content">
        <h2>Priority: URGENT - ACTION REQUIRED WITHIN 24 HOURS</h2>
        
        <div class="alert-box">
            <strong>⚠️ This vulnerability is actively being exploited in the wild according to CISA's Known Exploited Vulnerabilities catalog.</strong>
        </div>
        
        <h3>Asset Details</h3>
        <div class="metric">
            <div class="metric-label">Asset Name</div>
            <div class="metric-value">{{asset_name}}</div>
        </div>
        <div class="metric">
            <div class="metric-label">AES Score</div>
            <div class="metric-value">{{aes}}</div>
        </div>
        <div class="metric">
            <div class="metric-label">Asset Type</div>
            <div class="metric-value">{{asset_type}}</div>
        </div>
        
        <h3>Vulnerability Details</h3>
        <p><strong>CVE:</strong> {{cve_id}}</p>
        <p><strong>Plugin ID:</strong> {{plugin_id}}</p>
        <p><strong>Name:</strong> {{vulnerability_name}}</p>
        <p><strong>Severity:</strong> <span style="color: #d32f2f;">CRITICAL</span></p>
        <p><strong>VPR Score:</strong> {{vpr_score}} / 10.0</p>
        <p><strong>First Detected:</strong> {{first_seen}}</p>
        
        <h3>Impact Assessment</h3>
        <p>{{impact_description}}</p>
        
        <h3>Recommended Actions</h3>
        <ol>
            <li><strong>Immediate:</strong> {{remediation_step_1}}</li>
            <li><strong>Verification:</strong> {{remediation_step_2}}</li>
            <li><strong>Monitoring:</strong> {{remediation_step_3}}</li>
        </ol>
        
        <p style="margin-top: 30px;">
            <a href="https://cloud.tenable.com/vm/#/explore/assets/{{asset_id}}" class="button">View in Tenable →</a>
        </p>
        
        <hr style="margin: 30px 0; border: none; border-top: 1px solid #ddd;">
        <p style="font-size: 12px; color: #666;">
            This is an automated alert from Tenable Exposure Alert Notifier.<br>
            Rule: <strong>{{rule_name}}</strong><br>
            Sent: {{sent_at}}
        </p>
    </div>
</body>
</html>
```

**`daily_digest.html`:**
```html
<!DOCTYPE html>
<html>
<head>
    <style>
        body { font-family: Arial, sans-serif; line-height: 1.6; color: #333; }
        .header { background: #1976d2; color: white; padding: 20px; }
        .content { padding: 20px; }
        .metric-card { display: inline-block; width: 200px; margin: 10px; padding: 15px; background: #f5f5f5; border-radius: 8px; text-align: center; }
        .metric-value { font-size: 32px; font-weight: bold; color: #1976d2; }
        .metric-label { font-size: 14px; color: #666; }
        .critical { color: #d32f2f; }
        .high { color: #f57c00; }
        .good { color: #388e3c; }
        table { width: 100%; border-collapse: collapse; margin: 20px 0; }
        th { background: #f5f5f5; padding: 10px; text-align: left; }
        td { padding: 10px; border-bottom: 1px solid #ddd; }
    </style>
</head>
<body>
    <div class="header">
        <h1>📊 Daily Tenable Security Digest</h1>
        <p>{{date}}</p>
    </div>
    <div class="content">
        <h2>Good Morning Security Team,</h2>
        
        <h3>Yesterday's Security Snapshot</h3>
        <div class="metric-card">
            <div class="metric-value good">{{scans_completed}}</div>
            <div class="metric-label">Scans Completed</div>
        </div>
        <div class="metric-card">
            <div class="metric-value critical">{{new_critical_count}}</div>
            <div class="metric-label">New Critical</div>
        </div>
        <div class="metric-card">
            <div class="metric-value high">{{new_high_count}}</div>
            <div class="metric-label">New High</div>
        </div>
        <div class="metric-card">
            <div class="metric-value good">{{remediated_count}}</div>
            <div class="metric-label">Remediated</div>
        </div>
        
        <h3>Top 5 Riskiest Assets</h3>
        <table>
            <thead>
                <tr>
                    <th>Asset Name</th>
                    <th>AES Score</th>
                    <th>Critical Vulns</th>
                    <th>High Vulns</th>
                </tr>
            </thead>
            <tbody>
                {{#each top_assets}}
                <tr>
                    <td><a href="https://cloud.tenable.com/vm/#/explore/assets/{{id}}">{{name}}</a></td>
                    <td><span class="critical">{{aes}}</span></td>
                    <td>{{critical_count}}</td>
                    <td>{{high_count}}</td>
                </tr>
                {{/each}}
            </tbody>
        </table>
        
        <h3>Initiative Progress</h3>
        <ul>
            {{#each initiatives}}
            <li><strong>{{name}}:</strong> {{progress}}% complete ({{completed}}/{{total}} {{unit}})</li>
            {{/each}}
        </ul>
        
        <h3>Action Required Today</h3>
        <ul>
            {{#each action_items}}
            <li>{{.}}</li>
            {{/each}}
        </ul>
        
        <p style="margin-top: 30px;">
            <a href="https://cloud.tenable.com/vm/#/dashboards" style="background: #1976d2; color: white; padding: 10px 20px; text-decoration: none; border-radius: 4px;">View Full Dashboard →</a>
        </p>
        
        <hr style="margin: 30px 0; border: none; border-top: 1px solid #ddd;">
        <p style="font-size: 12px; color: #666;">
            Daily Tenable Security Digest | Sent: {{sent_at}}
        </p>
    </div>
</body>
</html>
```

**Template Variables:**
Templates use `{{variable_name}}` syntax for substitution. Available variables:
- Asset fields: `{{asset_name}}`, `{{asset_id}}`, `{{aes}}`, `{{acr}}`, `{{hostname}}`, `{{ip_address}}`
- Vulnerability fields: `{{cve_id}}`, `{{plugin_id}}`, `{{vulnerability_name}}`, `{{severity}}`, `{{vpr_score}}`
- Dates: `{{first_seen}}`, `{{last_seen}}`, `{{sent_at}}`, `{{date}}`
- Counts: `{{new_critical_count}}`, `{{new_high_count}}`, `{{asset_count}}`
- Custom: Any field from rule conditions or Tenable data

### Step 3.2: Send Email via SMTPS

```python
def send_email_smtps(recipients, subject, html_body, text_body=None):
    """
    Send email via SMTPS with TLS/SSL encryption
    """
    try:
        # Create message
        msg = MIMEMultipart('alternative')
        msg['From'] = SMTP_FROM
        msg['To'] = ', '.join(recipients)
        msg['Subject'] = subject
        msg['Date'] = formatdate(localtime=True)
        msg['Message-ID'] = make_msgid()
        
        # Add text and HTML parts
        if text_body:
            msg.attach(MIMEText(text_body, 'plain'))
        msg.attach(MIMEText(html_body, 'html'))
        
        # Connect to SMTP server with TLS/SSL
        if SMTP_USE_SSL:
            # Port 465 - Implicit TLS/SSL
            context = ssl.create_default_context()
            server = smtplib.SMTP_SSL(SMTP_HOST, SMTP_PORT, context=context)
        else:
            # Port 587 - Explicit TLS via STARTTLS
            server = smtplib.SMTP(SMTP_HOST, SMTP_PORT)
            context = ssl.create_default_context()
            server.starttls(context=context)
        
        # Authenticate
        server.login(SMTP_USERNAME, SMTP_PASSWORD)
        
        # Send email
        server.send_message(msg)
        server.quit()
        
        # Log success (mask password in logs)
        masked_password = SMTP_PASSWORD[:2] + '*' * (len(SMTP_PASSWORD) - 4) + SMTP_PASSWORD[-2:]
        print(f"✓ Email sent to {recipients}")
        print(f"  SMTP: {SMTP_HOST}:{SMTP_PORT} (TLS/SSL)")
        print(f"  Auth: {SMTP_USERNAME} / {masked_password}")
        
        return True
        
    except Exception as e:
        print(f"✗ Email send failed: {e}")
        return False
```

### Step 3.3: Track Notification

After successful send, record in notification history:

```json
{
  "id": "uuid-generated",
  "rule_name": "CISA KEV Detected",
  "asset_id": "17650dcf-2aa0-4839-851f-bb12f8c07be4",
  "finding_id": "plugin-253522-cve-2025-1234",
  "sent_at": "2026-06-23T15:30:00Z",
  "recipients": ["security-team@company.com", "ciso@company.com"],
  "subject": "🚨 CRITICAL: CISA KEV Detected on win-vuln-dc",
  "throttle_expires_at": "2026-06-23T16:30:00Z",  # Based on rule throttle setting
  "status": "sent"
}
```

Update `~/.tenable-alerts/notification_history.json` and `~/.tenable-alerts/last_state.json`.

---

## Phase 4: Reporting & Summary

### Step 4.1: Generate Run Summary

After evaluating all rules, generate a summary:

```
=== Exposure Alert Notifier - Run Summary ===
Run Date: 2026-06-23 15:30:00 UTC
Duration: 12.3 seconds

Tenable Data Retrieved:
  ✓ Critical Vulnerabilities: 1,783
  ✓ High Vulnerabilities: 4,521
  ✓ Assets Analyzed: 10,875
  ✓ CISA KEV List: 892 entries

Rules Evaluated: 10
  ✓ Enabled: 9
  ✗ Disabled: 1 (Weekly Executive Summary - not scheduled today)

Notifications Sent: 5
  🚨 CISA KEV Detected: 2 emails sent
  ⚠️ Crown Jewel Critical: 1 email sent
  📈 AES Spike: 1 email sent
  🔴 Production Critical: 1 email sent

Notifications Throttled: 3
  - Infrastructure Critical (throttle: 1 hour, last sent 45 minutes ago)
  - EOL Software Detection (throttle: weekly, sent 2 days ago)
  - Asset Owner Personalized (throttle: daily, sent 3 hours ago)

Notifications Queued: 0
Rate Limit Status: 5/100 emails sent today (95 remaining)

Next Scheduled Run:
  - Daily Security Digest: Tomorrow at 8:00 AM
  - Weekly Executive Summary: Next Monday at 9:00 AM
```

### Step 4.2: Error Handling

**SMTP Errors:**
- **Authentication Failed:** Check username/password, try App Password
- **Connection Refused:** Verify SMTP host/port, check firewall
- **TLS/SSL Error:** Ensure server supports TLS 1.2+, check certificate
- **Rate Limit:** SMTP server rejecting too many emails (respect rate limits)

**Tenable API Errors:**
- **Authentication Failed:** Check API keys
- **Rate Limit:** Implement exponential backoff
- **No Data:** Ensure scans have completed

**Rule Evaluation Errors:**
- **Invalid Field:** Field referenced in rule doesn't exist in data
- **Invalid Operator:** Operator not supported for field type
- **Template Error:** Variable in template not found in data

**Fallback Behavior:**
- If rule fails, log error and continue to next rule
- If email send fails, retry up to 3 times with exponential backoff
- If critical alert fails, send fallback email to admin

---

## Usage Examples

### Example 1: Initial Setup

```
User: "Run the Exposure Alert Notifier"

Assistant:
"I'm setting up the Exposure Alert Notifier...

✗ Configuration file not found: ~/.tenable-alerts/rules.yaml

Would you like me to create a starter configuration with common notification rules?
This will include:
- CISA KEV alerts (immediate)
- Crown jewel critical alerts
- Production asset alerts
- Daily digest
- Weekly executive summary

Create starter config? (yes/no)"

User: "yes"

Assistant:
"Creating configuration files...

✓ Created ~/.tenable-alerts/ directory
✓ Created rules.yaml with 10 starter rules
✓ Created templates/ directory with email templates
✓ Created notification_history.json

Now I need your SMTP server details:
SMTP Host: smtp.gmail.com
SMTP Port: 465
Use SSL (yes for port 465, no for port 587): yes
Username: alerts@yourcompany.com
Password: [hidden]
From Address: tenable-alerts@yourcompany.com

Testing SMTP connection...
✓ SMTP connection successful (TLS/SSL verified)

Configuration complete! Ready to monitor Tenable findings.

Run the notifier now to check for alerts? (yes/no)"
```

---

### Example 2: Running with Active Alerts

```
User: "Run the notifier"

Assistant:
"Analyzing Tenable environment for notification triggers...

✓ Retrieved 1,783 critical vulnerabilities
✓ Retrieved 10,875 assets
✓ Loaded 9 enabled rules
✓ Loaded notification history (23 previous notifications)

Evaluating rules...

Rule: "CISA KEV Detected"
  ✓ 2 matches found
    - win-vuln-dc: CVE-2025-1234 (Plugin 253522)
    - ln-dc: CVE-2025-5678 (Plugin 253523)
  ✓ Sending email to security-team@company.com, ciso@company.com
  ✓ Email sent successfully

Rule: "Crown Jewel Critical"
  ✓ 1 match found
    - win-vuln-email: CVE-2025-9999 (Plugin 250000)
  ⏸️ Throttled (last sent 30 minutes ago, throttle: 1 hour)

Rule: "AES Score Spike"
  ✓ 1 match found
    - prod-wordpress: AES increased from 560 → 760 (+200)
  ✓ Sending email to security-team@company.com
  ✓ Email sent successfully

... (evaluating remaining rules)

=== Summary ===
Notifications Sent: 3
Notifications Throttled: 2
Rate Limit: 3/100 emails today

Next scheduled notifications:
- Daily Digest: Tomorrow at 8:00 AM (if new findings)
- Weekly Summary: Next Monday at 9:00 AM

Done! Check your email for alerts."
```

---

### Example 3: Customizing Rules

```
User: "I want to add a rule for when SQL servers get critical vulnerabilities"

Assistant:
"I'll help you add a custom rule for SQL server critical vulnerabilities.

Opening ~/.tenable-alerts/rules.yaml...

Here's the rule I'll add:

```yaml
- name: "SQL Server Critical Vulnerabilities"
  enabled: true
  priority: high
  conditions:
    - field: "hostname"
      operator: "matches"
      value: "(sql|mysql|postgres|oracle|database)"
    - field: "severity"
      operator: "equals"
      value: "critical"
  actions:
    - type: "email"
      recipients: ["dba-team@company.com", "security-team@company.com"]
      subject: "🔴 Critical Vulnerability on SQL Server {{asset_name}}"
      template: "infrastructure_alert"
      throttle: "1 hour"
```

This rule will:
- Trigger when assets with 'sql', 'mysql', 'postgres', etc. in hostname
- Have critical severity vulnerabilities
- Email DBA team and security team
- Throttle to max 1 email per hour per asset

Want to customize anything? (recipients, throttle, subject, or say 'looks good')"

User: "looks good"

Assistant:
"✓ Rule added to ~/.tenable-alerts/rules.yaml
✓ Rule will be evaluated on next run

Test the rule now? (yes/no)"
```

---

## Security Best Practices

### Credential Protection

1. **Never log passwords in plaintext**
   - Mask in logs: `alerts@company.com / ab****gh`
   - Use environment variables or secure config files
   
2. **Restrict config file permissions**
   ```bash
   chmod 600 ~/.tenable-alerts/config.json
   chmod 700 ~/.tenable-alerts/
   ```

3. **Use App Passwords for Gmail**
   - Never use your main Gmail password
   - Generate at: https://myaccount.google.com/apppasswords

4. **Rotate credentials regularly**
   - SMTP passwords every 90 days
   - Tenable API keys every 180 days

### Email Security

1. **Always use SMTPS (TLS/SSL)**
   - Port 465 (SSL) or 587 (STARTTLS) only
   - Verify SSL certificates (no self-signed in production)

2. **Rate limiting**
   - Default: 100 emails/day max
   - Prevent accidental spam
   - Respect SMTP server limits

3. **SPF/DKIM/DMARC**
   - Ensure your domain has proper email authentication
   - Prevents emails from being marked as spam

### Notification Security

1. **Sanitize email content**
   - Don't include passwords or API keys in emails
   - Redact sensitive data (credit card numbers, SSNs)

2. **Use HTTPS links only**
   - All Tenable dashboard links should use HTTPS
   - Never send credentials in email links

3. **Recipient validation**
   - Verify email addresses before sending
   - Don't send to external domains without approval

---

## Troubleshooting

### Issue: "SMTP Authentication Failed"

**Cause:** Invalid username/password

**Solution:**
- **Gmail:** Use App Password, not regular password
  - Go to: https://myaccount.google.com/apppasswords
  - Generate password for "Mail" on "Other device"
- **Office 365:** Ensure "Authenticated SMTP" is enabled
- **Generic:** Verify credentials are correct

---

### Issue: "SSL Certificate Verification Failed"

**Cause:** Self-signed certificate or certificate mismatch

**Solution:**
```bash
# ONLY for testing/internal servers (NOT recommended for production)
export SMTP_VERIFY_CERT="false"
```

Better solution: Install proper SSL certificate on SMTP server

---

### Issue: "Connection Refused"

**Cause:** Wrong port or firewall blocking

**Solution:**
- Verify port: 465 for SSL, 587 for STARTTLS
- Check firewall: `telnet smtp.gmail.com 465`
- Try alternate port if one doesn't work

---

### Issue: "Too Many Emails Sent"

**Cause:** Rate limit exceeded

**Solution:**
- Check global rate limit in `rules.yaml`
- Adjust throttle settings on high-frequency rules
- Use daily digest instead of individual alerts for volume issues

---

### Issue: "Emails Going to Spam"

**Cause:** Poor email reputation or missing authentication

**Solution:**
- Check SPF/DKIM/DMARC records for your domain
- Use reputable SMTP service (Gmail, SendGrid, Office 365)
- Avoid spam-trigger words in subject lines
- Ensure proper HTML formatting in templates

---

## Advanced Configuration

### Custom Templates

Create your own email templates in `~/.tenable-alerts/templates/my_template.html`:

```html
<!DOCTYPE html>
<html>
<body>
    <h1>{{subject}}</h1>
    <p>Custom template with {{custom_field}}</p>
</body>
</html>
```

Reference in rules:
```yaml
template: "my_template"
```

### Dynamic Recipients

Use asset tags to determine recipients:

```yaml
recipients: ["{{asset_owner_email}}"]  # Looks up from asset tags
```

If asset has tag `System Owner:john@company.com`, email goes to John.

### Scheduled Rules (Cron)

Use cron expressions for scheduled rules:

```yaml
schedule: "0 8 * * *"  # 8 AM daily
schedule: "0 9 * * MON"  # 9 AM every Monday
schedule: "0 0 1 * *"  # Midnight on 1st of month
```

### Webhook Integration (Future)

Rules can also trigger webhooks instead of email:

```yaml
actions:
  - type: "webhook"
    url: "https://your-webhook.com/alert"
    method: "POST"
    headers:
      Authorization: "Bearer {{API_TOKEN}}"
    body: |
      {
        "asset": "{{asset_name}}",
        "severity": "{{severity}}",
        "cve": "{{cve_id}}"
      }
```

---

## Success Criteria

A successful Exposure Alert Notifier run achieves:

✅ **Secure Communication** - All emails sent via SMTPS (TLS/SSL)  
✅ **Rule Accuracy** - Rules correctly identify matching findings  
✅ **No Alert Fatigue** - Throttling prevents duplicate/spam notifications  
✅ **Timely Alerts** - Critical alerts sent within 1 minute of detection  
✅ **Clear Actionability** - Each email includes specific remediation steps  
✅ **Audit Trail** - All notifications logged for compliance

---

## Example Email Service Configurations

### Gmail (Port 465 - SSL)
```bash
export SMTP_HOST="smtp.gmail.com"
export SMTP_PORT="465"
export SMTP_USE_SSL="true"
export SMTP_USERNAME="your-email@gmail.com"
export SMTP_PASSWORD="your-16-char-app-password"
```

### Office 365 (Port 587 - STARTTLS)
```bash
export SMTP_HOST="smtp.office365.com"
export SMTP_PORT="587"
export SMTP_USE_SSL="false"  # Uses STARTTLS
export SMTP_USERNAME="alerts@yourcompany.com"
export SMTP_PASSWORD="your-password"
```

### SendGrid (Port 587)
```bash
export SMTP_HOST="smtp.sendgrid.net"
export SMTP_PORT="587"
export SMTP_USE_SSL="false"
export SMTP_USERNAME="apikey"  # Literally the word "apikey"
export SMTP_PASSWORD="your-sendgrid-api-key"
```

### Internal Exchange Server (Port 587)
```bash
export SMTP_HOST="mail.yourcompany.com"
export SMTP_PORT="587"
export SMTP_USE_SSL="false"
export SMTP_USERNAME="alerts@yourcompany.com"
export SMTP_PASSWORD="your-password"
```

---

**Remember:** Your notification rules define when alerts are sent. The skill simply evaluates those rules and sends secure, encrypted emails when conditions are met. Start with conservative throttling and adjust based on team feedback.
