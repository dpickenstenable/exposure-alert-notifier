# Custom Notification Rules Guide

The Exposure Alert Notifier is **completely customizable**. You can create any type of alert based on **any combination of conditions** from your Tenable data.

---

## 🎯 Rule Philosophy

**You define:**
- WHAT triggers the alert (conditions)
- WHO receives it (recipients)
- WHEN it sends (throttle/schedule)
- HOW it looks (email template)

**The skill just evaluates your rules and sends emails when conditions match.**

---

## 📋 Complete Rule Syntax

```yaml
- name: "Your Custom Rule Name"
  enabled: true                    # true/false
  priority: critical               # critical, high, medium, low
  description: "What this rule does"
  
  # OPTIONAL: Schedule (cron format) - for digest/summary rules
  schedule: "0 8 * * *"           # Daily at 8 AM
  
  # CONDITIONS: All must be true for alert to send
  conditions:
    - field: "field_name"         # See available fields below
      operator: "operator_type"   # See available operators below
      value: "comparison_value"   # String, number, array, or boolean
    
    # Add as many conditions as needed - ALL must match
    - field: "another_field"
      operator: "another_operator"
      value: "another_value"
  
  # ACTIONS: What happens when conditions match
  actions:
    - type: "email"
      recipients: ["email1@company.com", "email2@company.com"]
      subject: "Email subject with {{variables}}"
      template: "template_name"   # HTML template file
      throttle: "none"             # none, 1 hour, 6 hours, daily, weekly
```

---

## 🔍 Available Fields (Conditions)

### Vulnerability Fields
```yaml
field: "plugin_id"              # Tenable plugin ID (e.g., "253522")
field: "plugin_name"            # Plugin name (e.g., "Microsoft Edge CVE-2025-9132")
field: "plugin_family"          # Plugin family (e.g., "Windows", "Ubuntu Local Security Checks")
field: "cve_id"                 # CVE ID (e.g., "CVE-2025-9132")
field: "severity"               # critical, high, medium, low, info
field: "vpr_score"              # Vulnerability Priority Rating (0.0 - 10.0)
field: "cvss_score"             # CVSS Base Score (0.0 - 10.0)
field: "cvss_temporal_score"    # CVSS Temporal Score
field: "exploit_available"      # true/false - Known exploit exists
field: "patch_available"        # true/false - Vendor patch available
field: "cisa_kev"               # true/false - On CISA Known Exploited list
field: "vulnerability_count"    # Number of assets affected by this vulnerability
```

### Asset Fields
```yaml
field: "asset_id"               # Tenable asset UUID
field: "asset_name"             # Asset name/hostname
field: "hostname"               # Hostname (use for pattern matching)
field: "ip_address"             # IP address
field: "aes"                    # Asset Exposure Score (0-1000)
field: "acr"                    # Asset Criticality Rating (1-10)
field: "aes_delta"              # Change in AES since last check
field: "asset_class"            # DEVICE, APPLICATION, etc.
field: "asset_tags"             # Array of "Category:Value" tag pairs
field: "operating_system"       # OS name
field: "network_id"             # Network segment ID
```

### Time-Based Fields
```yaml
field: "first_seen"             # When vulnerability was first detected
field: "last_seen"              # When vulnerability was last detected
field: "age_in_days"            # How long vulnerability has existed
field: "time_window"            # Use with "within" operator
```

### Aggregate Fields (for digest/summary rules)
```yaml
field: "new_critical_count"     # Number of new critical vulns today
field: "new_high_count"         # Number of new high vulns today
field: "total_vulnerability_count"
field: "assets_scanned_today"
```

---

## ⚙️ Available Operators

```yaml
operator: "equals"              # Exact match (=)
operator: "not_equals"          # Not equal (!=)
operator: "greater_than"        # Numeric greater than (>)
operator: "less_than"           # Numeric less than (<)
operator: "greater_than_or_equal"  # Numeric (>=)
operator: "less_than_or_equal"     # Numeric (<=)
operator: "in"                  # Value is in array ["a", "b", "c"]
operator: "not_in"              # Value is not in array
operator: "contains"            # String/array contains substring
operator: "not_contains"        # String/array does not contain
operator: "matches"             # Regex pattern match
operator: "exists"              # Field exists (useful for tags)
operator: "within"              # Time-based (e.g., "within 24 hours")
```

---

## 🎨 Custom Alert Examples

### Example 1: Specific CVE Alert
Alert when a specific CVE affects any asset:

```yaml
- name: "CVE-2025-1234 Detection"
  enabled: true
  priority: critical
  conditions:
    - field: "cve_id"
      operator: "equals"
      value: "CVE-2025-1234"
  actions:
    - type: "email"
      recipients: ["security-team@company.com"]
      subject: "🚨 CVE-2025-1234 Detected on {{asset_name}}"
      template: "crown_jewel_alert"
      throttle: "none"
```

---

### Example 2: Network Segment Alert
Alert for critical vulnerabilities on a specific network:

```yaml
- name: "DMZ Critical Vulnerabilities"
  enabled: true
  priority: critical
  conditions:
    - field: "ip_address"
      operator: "matches"
      value: "^10\\.5\\."  # Regex: IPs starting with 10.5.
    - field: "severity"
      operator: "equals"
      value: "critical"
  actions:
    - type: "email"
      recipients: ["network-team@company.com"]
      subject: "Critical Vulnerability in DMZ: {{asset_name}}"
      template: "infrastructure_alert"
      throttle: "2 hours"
```

---

### Example 3: High VPR Score Alert
Alert when Vulnerability Priority Rating is very high:

```yaml
- name: "VPR Score 9+ Alert"
  enabled: true
  priority: high
  conditions:
    - field: "vpr_score"
      operator: "greater_than_or_equal"
      value: 9.0
  actions:
    - type: "email"
      recipients: ["security-team@company.com"]
      subject: "High VPR Vulnerability: {{plugin_name}} on {{asset_name}}"
      template: "crown_jewel_alert"
      throttle: "daily"
```

---

### Example 4: Tag-Based Owner Notification
Send personalized alerts to asset owners using tags:

```yaml
- name: "Asset Owner Critical Notification"
  enabled: true
  priority: high
  conditions:
    - field: "asset_tags"
      operator: "exists"
      value: "Owner"  # Tag category "Owner" exists
    - field: "severity"
      operator: "equals"
      value: "critical"
  actions:
    - type: "email"
      recipients: ["{{owner_email}}"]  # Dynamic from asset tag
      subject: "Action Required: Critical Vuln on Your Asset {{asset_name}}"
      template: "asset_owner_alert"
      throttle: "daily"
```

---

### Example 5: Exploit Available Alert
Alert when a vulnerability has a known exploit:

```yaml
- name: "Exploit Available Alert"
  enabled: true
  priority: critical
  conditions:
    - field: "exploit_available"
      operator: "equals"
      value: true
    - field: "severity"
      operator: "in"
      value: ["critical", "high"]
    - field: "aes"
      operator: "greater_than"
      value: 700
  actions:
    - type: "email"
      recipients: ["security-team@company.com", "incident-response@company.com"]
      subject: "⚠️ Exploitable Vulnerability on {{asset_name}} (AES: {{aes}})"
      template: "cisa_kev_alert"
      throttle: "1 hour"
```

---

### Example 6: Operating System Specific
Alert for vulnerabilities on specific OS:

```yaml
- name: "Windows Server Critical"
  enabled: true
  priority: high
  conditions:
    - field: "operating_system"
      operator: "contains"
      value: "Windows Server"
    - field: "severity"
      operator: "equals"
      value: "critical"
  actions:
    - type: "email"
      recipients: ["windows-admins@company.com"]
      subject: "Windows Server Critical: {{plugin_name}}"
      template: "infrastructure_alert"
      throttle: "4 hours"
```

---

### Example 7: Volume Threshold Alert
Alert when the same vulnerability affects many assets:

```yaml
- name: "Widespread Vulnerability Campaign"
  enabled: true
  priority: high
  conditions:
    - field: "vulnerability_count"
      operator: "greater_than"
      value: 100  # Same vuln on 100+ assets
    - field: "severity"
      operator: "in"
      value: ["critical", "high"]
  actions:
    - type: "email"
      recipients: ["patch-management@company.com"]
      subject: "Widespread: {{plugin_name}} affects {{vulnerability_count}} assets"
      template: "volume_campaign_alert"
      throttle: "daily"
```

---

### Example 8: Age-Based Alert
Alert for old, unpatched vulnerabilities:

```yaml
- name: "Long-Standing Critical Vulnerabilities"
  enabled: true
  priority: medium
  conditions:
    - field: "age_in_days"
      operator: "greater_than"
      value: 90  # 90+ days old
    - field: "severity"
      operator: "equals"
      value: "critical"
  actions:
    - type: "email"
      recipients: ["management@company.com"]
      subject: "Unpatched for 90+ Days: {{plugin_name}} on {{asset_name}}"
      template: "crown_jewel_alert"
      throttle: "weekly"
```

---

### Example 9: Multi-Condition Complex Rule
Alert with multiple specific conditions:

```yaml
- name: "Internet-Facing Database Critical"
  enabled: true
  priority: critical
  conditions:
    - field: "hostname"
      operator: "matches"
      value: "(sql|mysql|postgres|oracle|db)"
    - field: "asset_tags"
      operator: "contains"
      value: "Exposure:internet-facing"
    - field: "severity"
      operator: "equals"
      value: "critical"
    - field: "aes"
      operator: "greater_than"
      value: 800
  actions:
    - type: "email"
      recipients: ["ciso@company.com", "dba-team@company.com"]
      subject: "🚨 CRITICAL: Internet-Facing Database {{asset_name}}"
      template: "crown_jewel_alert"
      throttle: "none"
```

---

### Example 10: Scheduled Weekly Summary
Weekly executive report (no conditions, just schedule):

```yaml
- name: "Weekly Security Summary"
  enabled: true
  priority: low
  schedule: "0 9 * * MON"  # Every Monday at 9 AM
  actions:
    - type: "email"
      recipients: ["executives@company.com"]
      subject: "Weekly Security Summary - Week of {{week_start}}"
      template: "executive_summary"
      throttle: "weekly"
```

---

### Example 11: Compliance-Focused Alert
Alert for PCI DSS in-scope assets:

```yaml
- name: "PCI DSS Asset Critical"
  enabled: true
  priority: critical
  conditions:
    - field: "asset_tags"
      operator: "contains"
      value: "Compliance:pci-dss"
    - field: "severity"
      operator: "in"
      value: ["critical", "high"]
  actions:
    - type: "email"
      recipients: ["compliance-team@company.com", "security-team@company.com"]
      subject: "PCI DSS Asset Alert: {{asset_name}}"
      template: "infrastructure_alert"
      throttle: "2 hours"
```

---

### Example 12: No Patch Available Alert
Alert when critical vuln has no vendor patch:

```yaml
- name: "Critical No Patch Available"
  enabled: true
  priority: critical
  conditions:
    - field: "severity"
      operator: "equals"
      value: "critical"
    - field: "patch_available"
      operator: "equals"
      value: false
    - field: "aes"
      operator: "greater_than"
      value: 700
  actions:
    - type: "email"
      recipients: ["security-team@company.com"]
      subject: "No Patch Available: {{plugin_name}} on {{asset_name}}"
      template: "crown_jewel_alert"
      throttle: "6 hours"
```

---

## 🎨 Creating Custom Email Templates

You can create your own email templates for any alert type.

### Step 1: Create Template File

Create `~/.tenable-alerts/templates/my_custom_template.html`:

```html
<!DOCTYPE html>
<html>
<head>
    <style>
        body { font-family: Arial, sans-serif; }
        .header { background: #YOUR_COLOR; color: white; padding: 20px; }
    </style>
</head>
<body>
    <div class="header">
        <h1>{{custom_title}}</h1>
    </div>
    <div class="content">
        <p>Asset: {{asset_name}}</p>
        <p>Vulnerability: {{plugin_name}}</p>
        <p>Your custom content here...</p>
        
        <!-- Use ANY field from your Tenable data -->
        <p>AES: {{aes}}</p>
        <p>IP: {{ip_address}}</p>
        
        <a href="https://cloud.tenable.com/vm/#/explore/assets/{{asset_id}}">View in Tenable</a>
    </div>
</body>
</html>
```

### Step 2: Use in Rule

```yaml
actions:
  - type: "email"
    template: "my_custom_template"  # Filename without .html
```

---

## 🔄 Dynamic Recipients

### Using Asset Tags for Dynamic Recipients

If your assets have an "Owner" tag with email addresses:

```yaml
recipients: ["{{owner_email}}"]
```

The skill will look up the asset's "Owner" tag value and send to that email.

### Multiple Recipients

```yaml
recipients: [
  "primary@company.com",
  "backup@company.com",
  "{{owner_email}}",  # Dynamic from tag
  "team-alias@company.com"
]
```

---

## ⏰ Throttling Options

Control how often alerts are sent:

```yaml
throttle: "none"         # Send every time conditions match (use sparingly!)
throttle: "30 minutes"   # Max 1 alert per 30 minutes per asset
throttle: "1 hour"       # Max 1 alert per hour per asset
throttle: "6 hours"      # Max 1 alert per 6 hours per asset
throttle: "12 hours"     # Max 1 alert per 12 hours per asset
throttle: "daily"        # Max 1 alert per day (00:00-23:59)
throttle: "weekly"       # Max 1 alert per week (Monday-Sunday)
throttle: "monthly"      # Max 1 alert per month
```

**Best Practices:**
- Critical alerts (CISA KEV): `"none"` or `"1 hour"`
- High priority: `"2 hours"` to `"6 hours"`
- Medium priority: `"daily"`
- Summary/digest: `"weekly"` or `"monthly"`

---

## 📅 Scheduled Alerts (Cron)

For digest/summary reports, use cron syntax:

```yaml
schedule: "0 8 * * *"      # Daily at 8:00 AM
schedule: "0 9 * * MON"    # Every Monday at 9:00 AM
schedule: "0 0 1 * *"      # First day of month at midnight
schedule: "0 17 * * FRI"   # Every Friday at 5:00 PM
schedule: "*/30 * * * *"   # Every 30 minutes
```

**Format:** `minute hour day month day_of_week`

---

## 🧪 Testing Your Custom Rules

### Method 1: Enable Test Rule

Add this to your `rules.yaml`:

```yaml
- name: "Test My Custom Rule"
  enabled: true
  priority: low
  conditions:
    - field: "severity"
      operator: "equals"
      value: "critical"
  actions:
    - type: "email"
      recipients: ["your-email@company.com"]
      subject: "Test Alert"
      template: "test_alert"
      throttle: "none"
```

### Method 2: Use Test Script

```bash
python3 ~/.tenable-alerts/test_one_alert.py
```

### Method 3: Dry Run Mode

Set environment variable to see what WOULD be sent without actually sending:

```bash
export ALERT_DRY_RUN="true"
# Invoke the skill - it will show what would be sent without sending
```

---

## 💡 Rule Design Best Practices

### 1. Start Specific, Then Broaden

Start with very specific rules and loosen conditions over time:

```yaml
# Start: Very specific
conditions:
  - field: "hostname"
    operator: "equals"
    value: "prod-db-01"
  - field: "severity"
    operator: "equals"
    value: "critical"

# Later: Broaden to all prod databases
conditions:
  - field: "hostname"
    operator: "matches"
    value: "^prod-db-"
  - field: "severity"
    operator: "in"
    value: ["critical", "high"]
```

### 2. Use Priority Correctly

- **critical**: Requires immediate action (< 24 hours)
- **high**: Action required soon (< 7 days)
- **medium**: Standard remediation timeline (< 30 days)
- **low**: Informational or long-term items

### 3. Layer Your Alerts

Create multiple rules that build on each other:

```yaml
# Layer 1: Ultra-critical (CISA KEV)
- name: "CISA KEV"
  conditions: [cisa_kev = true]
  throttle: "none"

# Layer 2: Crown Jewels
- name: "Crown Jewel Critical"
  conditions: [aes > 900, severity = critical]
  throttle: "1 hour"

# Layer 3: All Critical
- name: "Any Critical"
  conditions: [severity = critical]
  throttle: "daily"
```

### 4. Avoid Alert Fatigue

- Use throttling on high-frequency rules
- Combine similar alerts into digests
- Set appropriate priority levels
- Use daily summaries for lower-priority items

---

## 📋 Example: Complete Custom Scenario

**Scenario:** "Alert me when any Linux server in the production environment has a critical vulnerability with VPR > 8.0, and send to the Linux team + security team, but only once per day per asset."

```yaml
- name: "Production Linux Critical - High VPR"
  enabled: true
  priority: critical
  description: "Critical vulnerabilities on production Linux servers with high VPR"
  
  conditions:
    # Production environment
    - field: "asset_tags"
      operator: "contains"
      value: "Environment:production"
    
    # Linux operating system
    - field: "operating_system"
      operator: "matches"
      value: "(Linux|Ubuntu|CentOS|RHEL|Debian)"
    
    # Critical severity
    - field: "severity"
      operator: "equals"
      value: "critical"
    
    # High VPR score
    - field: "vpr_score"
      operator: "greater_than"
      value: 8.0
  
  actions:
    - type: "email"
      recipients: 
        - "linux-team@company.com"
        - "security-team@company.com"
        - "{{owner_email}}"  # Also notify asset owner if tagged
      subject: "🚨 Production Linux Critical: {{plugin_name}} on {{asset_name}}"
      template: "crown_jewel_alert"
      throttle: "daily"
```

---

## 🎯 You Can Create Alerts For:

✅ Specific CVEs  
✅ Specific assets (by name, IP, or ID)  
✅ Network segments (IP ranges)  
✅ Operating systems  
✅ Asset tags (owner, environment, compliance)  
✅ VPR/CVSS score thresholds  
✅ AES/ACR score thresholds  
✅ Exploit availability  
✅ Patch availability  
✅ CISA KEV vulnerabilities  
✅ Plugin families  
✅ Vulnerability age  
✅ Volume thresholds (same vuln on many assets)  
✅ Time-based digests and summaries  
✅ Compliance-specific (PCI DSS, HIPAA, etc.)  
✅ ANY combination of the above  

---

## 🚀 Get Started

1. **Copy an example rule** from this guide
2. **Modify conditions** to match your needs
3. **Update recipients** to your team emails
4. **Add to `~/.tenable-alerts/rules.yaml`**
5. **Test** with the test script
6. **Enable** and invoke the skill

**The sky's the limit - if you can query it in Tenable, you can alert on it!**
