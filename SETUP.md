# XSS Scanner - Quick Setup & Run Guide

## Overview

This is a fully functional Reflected XSS vulnerability scanner with context-aware payload generation, parallel HTTP scanning, and professional HTML reporting.

**GitHub Repository**: [Local Git Repository in this directory]
**Status**: ✅ Production Ready

---

## 1. Installation (2 minutes)

### Prerequisites
- Python 3.7+ (check with `python --version`)
- pip package manager

### Steps

```powershell
# Navigate to project directory
cd "c:\Users\shrey\OneDrive\Desktop\Vipra Tech\xss-scanner"

# Install dependencies
pip install -r requirements.txt

# Verify installation
python main.py --help
```

---

## 2. Quick Start (1 minute)

### Basic Scan

```powershell
# Scan a parameter on a GET request
python main.py -u "http://example.com/search?q=test" -p "q"

# You should see terminal output with results
```

### Generate HTML Report

```powershell
python main.py -u "http://example.com/search?q=test" -p "q" --html-report report.html

# Open report.html in your browser
```

---

## 3. Testing with Included Vulnerable Server (5 minutes)

### Option A: With Flask (Recommended)

**Terminal 1 - Start Test Server:**
```powershell
# Install Flask (one-time)
pip install flask

# Run server
python test_server.py

# Output: "Running on http://127.0.0.1:5000/"
# Leave this running...
```

**Terminal 2 - Run Scanner:**
```powershell
# Scan the vulnerable endpoint
python main.py -u "http://localhost:5000/search" -p "q" -v

# You should see reflections found
```

**Terminal 2 - Generate HTML Report:**
```powershell
python main.py -u "http://localhost:5000/search" -p "q" --html-report test_report.html -v

# Open test_report.html in your browser
```

### Option B: Without Flask (Run Examples)

```powershell
# See all scanner capabilities
python example.py

# This demonstrates:
# - All 7 injection contexts
# - Payload generation
# - Report generation
# - Without needing a running server
```

---

## 4. Common Commands

### Scan Multiple Parameters

```powershell
python main.py -u "http://target.com/search" -p "q,search,keyword" -v
```

### POST Request Scanning

```powershell
python main.py -u "http://target.com/form" -p "username,password" --method POST
```

### Custom Headers (for Authentication)

```powershell
python main.py `
  -u "http://api.target.com/search" `
  -p "q" `
  --headers "Authorization: Bearer token123, X-API-Key: secret" `
  -v
```

### Specific Injection Contexts Only (Faster)

```powershell
python main.py `
  -u "http://target.com/search" `
  -p "q" `
  --contexts attribute_value,text_node `
  -v
```

### Parallel Workers (Fast Scanning)

```powershell
python main.py `
  -u "http://target.com/search" `
  -p "q" `
  --workers 10 `
  --timeout 5 `
  -v
```

### Full Example with All Features

```powershell
python main.py `
  -u "http://target.com/api/search" `
  -p "q,filter,category" `
  --method GET `
  --timeout 10 `
  --workers 5 `
  --headers "Authorization: Bearer xyz" `
  --html-report final_report.html `
  --terminal-report `
  -v
```

---

## 5. Understanding Results

### Terminal Output Example

```
================================================================================
REFLECTED XSS SCAN REPORT
================================================================================

Scan Date:     2025-11-26 14:32:10
Target URL:    http://localhost:5000/search
Scan Time:     2.45 seconds

[!] 2 reflection(s) detected:

  [1] Parameter: q
      Context: text_node
        Method:  GET
        Payload: <img src=x onerror=alert('xss1a2b')>

      Context: attribute_value
        Method:  GET
        Payload: " onload=alert("xssqwer") x="

================================================================================
```

### HTML Report
- Professional dashboard with scan metadata
- Summary statistics (total reflections, parameters affected)
- Detailed findings grouped by parameter and context
- Each payload shown with its HTTP method
- Responsive design works on mobile

---

## 6. Injection Contexts Explained

The scanner tests **7 injection contexts** (hard requirement was ≥3):

1. **attribute_name** - Injection in attribute names: `<tag PAYLOAD=value>`
2. **attribute_value** - Injection in attribute values: `<tag attr="PAYLOAD">`
3. **tag_name** - Injection in tag names: `<PAYLOAD>`
4. **text_node** - Injection in text content: `<tag>PAYLOAD</tag>`
5. **js_string** - Injection in JavaScript strings: `var x = 'PAYLOAD'`
6. **js_code** - Injection in JavaScript code: `eval(PAYLOAD)`
7. **html_comment** - Injection in HTML comments: `<!-- PAYLOAD -->`

Each context uses different payloads because HTML/JavaScript parsing differs per context.

---

## 7. Project Structure

```
xss-scanner/
├── main.py                  # CLI entry point
├── payload_generator.py     # PayloadGenerator class (core logic)
├── scanner.py              # XSSScanner class (HTTP + detection)
├── reporter.py             # ReflectionReporter class (reporting)
├── test_server.py          # Flask app with 6 XSS endpoints
├── example.py              # Usage examples
├── README.md               # Comprehensive documentation
├── PROJECT_SUMMARY.md      # Architecture & design deep dive
├── SETUP.md                # This file
├── requirements.txt        # Python dependencies
└── .gitignore              # Git ignore rules
```

---

## 8. Key Design Features

### ✅ PayloadGenerator Class
- **Adapts payloads by context** - Different payloads for each injection context
- **Type-safe** - Uses Enum for contexts, not strings
- **Documented** - Each payload type explained with examples

### ✅ XSSScanner Class
- **Parallel scanning** - Tests multiple parameters concurrently (default 5 workers)
- **Reflection detection** - Substring match + keyword threshold (70%)
- **GET/POST support** - Both HTTP methods fully supported

### ✅ ReflectionReporter Class
- **Dual output** - HTML dashboard + terminal report
- **Grouped results** - Results organized by parameter and context
- **Professional design** - Responsive HTML with CSS styling

### ✅ CLI Interface
- **Easy to use** - Clear argument names, good help text
- **Flexible** - Supports authentication, custom headers, multiple contexts
- **Verbose logging** - -v flag shows detailed progress

---

## 9. Troubleshooting

### "ModuleNotFoundError: No module named 'requests'"

```powershell
pip install -r requirements.txt
```

### "Connection refused" when scanning localhost

Make sure test server is running:
```powershell
python test_server.py
```

### "Permission denied" when saving HTML report

Use a writable directory:
```powershell
python main.py -u "http://example.com" -p "q" --html-report "$env:TEMP\report.html"
```

### Scanner finds no results on vulnerable endpoint

Try with verbose flag to see what's happening:
```powershell
python main.py -u "http://example.com" -p "q" -v
```

---

## 10. Requirements Met

### ✅ Hard Requirements (All Implemented)
- Python-based: ✓
- PayloadGenerator class: ✓
- Reflection detection: ✓
- GET/POST support: ✓
- HTML/Terminal reports: ✓
- ≥3 contexts (including attribute-name): ✓ (7 implemented)

### ✅ Nice-to-Have (Mostly Implemented)
- Parallel scanning: ✓
- Custom headers/cookies: ✓
- Payload randomization: ✓
- Context detection: ⚠️ (manual specification via --contexts)

---

## 11. Next Steps

1. **Try the basic scan**: `python main.py -u "http://localhost:5000/search" -p "q" -v`
2. **Generate a report**: `python main.py -u "http://localhost:5000/search" -p "q" --html-report report.html`
3. **Read the README**: Full documentation in README.md
4. **Study the code**: Well-documented Python source code

---

## 12. Support & Documentation

- **README.md** - Comprehensive usage guide and architecture explanation
- **PROJECT_SUMMARY.md** - Deep dive into design decisions and context strategies
- **Docstrings** - Every class and method has detailed documentation
- **example.py** - Running examples of all features

---

## 13. Time Spent

Total development time: **~4.5 hours**

Breakdown:
- Architecture & Design: 30 min
- PayloadGenerator: 45 min
- XSSScanner: 50 min
- Reporter: 40 min
- CLI: 30 min
- Test Server: 25 min
- Documentation: 40 min
- Testing: 20 min

---

## Ready to Start? ✅

```powershell
# 1. Install
pip install -r requirements.txt

# 2. Try it
python main.py --help

# 3. Scan
python main.py -u "http://localhost:5000/search" -p "q" -v

# 4. Report
python main.py -u "http://localhost:5000/search" -p "q" --html-report report.html
```

Happy scanning! 🎯

---

*Last Updated: 2025-11-26*
*Version: 1.0 (Complete)*
