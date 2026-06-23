# Exposure Alert Notifier - Quick Reference

## 📝 Rule Template

```yaml
- name: "My Alert Name"
  enabled: true
  priority: critical  # critical, high, medium, low
  description: "What this does"
  
  # Optional: Schedule for digest/summary rules
  schedule: "0 8 * * *"  # Cron format
  
  conditions:
    - field: "field_name"
      operator: "operator_type"
      value: "value"
  
  actions:
    - type: "email"
      recipients: ["email@company.com"]
      subject: "Subject with {{variables}}"
      template: "template_name"
      throttle: "1 hour"  # none, 1 hour, daily, weekly
```

---

## 🔍 Common Fields

| Field | Type | Example |
|-------|------|---------|
| `severity` | String | "critical", "high", "medium", "low" |
| `aes` | Number | 948 (0-1000) |
| `acr` | Number | 9 (1-10) |
| `vpr_score` | Number | 8.5 (0.0-10.0) |
| `plugin_id` | String | "253522" |
| `plugin_name` | String | "Microsoft Edge CVE..." |
| `cve_id` | String | "CVE-2025-1234" |
| `asset_name` | String | "win-vuln-dc" |
| `hostname` | String | "prod-db-01" |
| `ip_address` | String | "10.0.0.5" |
| `operating_system` | String | "Windows Server 2019" |
| `asset_tags` | Array | ["Environment:production"] |
| `exploit_available` | Boolean | true/false |
| `patch_available` | Boolean | true/false |
| `cisa_kev` | Boolean | true/false |
| `age_in_days` | Number | 90 |

---

## ⚙️ Common Operators

| Operator | Use Case | Example |
|----------|----------|---------|
| `equals` | Exact match | `severity = "critical"` |
| `not_equals` | Not equal | `severity != "info"` |
| `greater_than` | Numeric > | `aes > 900` |
| `less_than` | Numeric < | `vpr_score < 3.0` |
| `in` | Match any in list | `severity in ["critical", "high"]` |
| `contains` | String/array contains | `hostname contains "prod"` |
| `matches` | Regex pattern | `hostname matches "^prod-"` |
| `exists` | Field exists | `asset_tags exists "Owner"` |

---

## 🎯 Quick Examples

### CISA KEV
```yaml
conditions:
  - field: "cisa_kev"
    operator: "equals"
    value: true
```

### Crown Jewels (High AES)
```yaml
conditions:
  - field: "aes"
    operator: "greater_than"
    value: 900
  - field: "severity"
    operator: "equals"
    value: "critical"
```

### Production Assets
```yaml
conditions:
  - field: "hostname"
    operator: "matches"
    value: "^prod-"
  - field: "severity"
    operator: "equals"
    value: "critical"
```

### Specific OS
```yaml
conditions:
  - field: "operating_system"
    operator: "contains"
    value: "Windows Server"
```

### High VPR Score
```yaml
conditions:
  - field: "vpr_score"
    operator: "greater_than_or_equal"
    value: 8.0
```

### Network Segment
```yaml
conditions:
  - field: "ip_address"
    operator: "matches"
    value: "^10\\.5\\."  # 10.5.x.x
```

### Tag-Based
```yaml
conditions:
  - field: "asset_tags"
    operator: "contains"
    value: "Compliance:pci-dss"
```

### Exploit Available
```yaml
conditions:
  - field: "exploit_available"
    operator: "equals"
    value: true
```

### Old Vulnerabilities
```yaml
conditions:
  - field: "age_in_days"
    operator: "greater_than"
    value: 90
```

---

## ⏰ Throttle Options

```yaml
throttle: "none"         # Every time (use sparingly!)
throttle: "1 hour"       # Max once per hour
throttle: "6 hours"      # Max once per 6 hours
throttle: "daily"        # Max once per day
throttle: "weekly"       # Max once per week
```

---

## 📅 Cron Schedule Examples

```yaml
schedule: "0 8 * * *"      # Daily at 8 AM
schedule: "0 9 * * MON"    # Monday at 9 AM
schedule: "0 17 * * FRI"   # Friday at 5 PM
schedule: "0 0 1 * *"      # 1st of month
```

---

## 🎨 Available Templates

- `test_alert` - Simple test email
- `cisa_kev_alert` - CISA KEV alert (red theme)
- `crown_jewel_alert` - Crown jewel alert (yellow banner)
- `infrastructure_alert` - Infrastructure alerts
- `production_alert` - Production asset alerts
- `asset_owner_alert` - Personalized owner alerts
- Create your own in `~/.tenable-alerts/templates/`

---

## 🧪 Testing

```bash
# Test SMTP
python3 ~/.tenable-alerts/test_smtp.py

# Test single alert
python3 ~/.tenable-alerts/test_one_alert.py

# Run full notifier
# In Claude Code: "Run the Exposure Alert Notifier"
```

---

## 📧 Email Variables

Use `{{variable}}` in subject lines and templates:

```
{{asset_name}}        - Asset hostname
{{asset_id}}          - Asset UUID
{{ip_address}}        - Asset IP
{{aes}}               - AES score
{{acr}}               - ACR rating
{{plugin_id}}         - Plugin ID
{{plugin_name}}       - Plugin name
{{cve_id}}            - CVE ID
{{severity}}          - Severity level
{{vpr_score}}         - VPR score
{{first_seen}}        - First detected date
{{rule_name}}         - Rule name
{{sent_at}}           - Timestamp
```

---

## 🔗 Tenable VM URLs

```
Asset View:
https://cloud.tenable.com/vm/#/explore/assets/{{asset_id}}

Vulnerabilities:
https://cloud.tenable.com/vm/#/explore/findings/host-vulnerabilities

Dashboards:
https://cloud.tenable.com/vm/#/dashboards
```

---

## 💡 Pro Tips

1. **Start specific, broaden later** - Begin with tight conditions
2. **Use throttling** - Prevent alert fatigue
3. **Test first** - Always test new rules with test script
4. **Layer alerts** - Critical → High → Medium
5. **Name clearly** - "Production Linux Critical" not "Rule 5"
6. **Document why** - Use description field
7. **Review quarterly** - Adjust rules as environment changes

---

## 📁 File Locations

```
~/.tenable-alerts/
├── rules.yaml                 # Your notification rules
├── templates/                 # Email templates
│   ├── test_alert.html
│   ├── cisa_kev_alert.html
│   └── crown_jewel_alert.html
├── notification_history.json  # Sent notifications
├── last_state.json           # Previous state
├── README.md                  # Full documentation
├── CUSTOM_RULES_GUIDE.md     # Detailed examples
└── QUICK_REFERENCE.md        # This file
```

---

## 🆘 Common Issues

**No alerts received?**
- Check `enabled: true`
- Verify conditions match your data
- Check throttle settings
- Review notification_history.json

**Too many alerts?**
- Increase throttle duration
- Make conditions more specific
- Combine into daily digest

**Wrong email format?**
- Check template file exists
- Verify {{variables}} are correct
- Test SMTP connection

---

**Full documentation:** `~/.tenable-alerts/CUSTOM_RULES_GUIDE.md`
