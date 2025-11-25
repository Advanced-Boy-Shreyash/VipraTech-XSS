# XSS Scanner - Reflected XSS Vulnerability Detection

A Python-based Reflected XSS scanner that injects payloads dynamically across multiple injection contexts, detects reflections in HTTP responses, and generates detailed HTML and terminal reports.

## Overview

This tool automates the discovery of Reflected Cross-Site Scripting (XSS) vulnerabilities by:

1. **Injecting context-aware payloads** - Generates different payloads for each injection context (attribute names, values, tags, text nodes, JavaScript, etc.)
2. **Sending HTTP requests** - Tests parameters via GET and POST methods with parallel scanning support
3. **Detecting reflections** - Uses substring matching and partial keyword analysis to identify successful payload reflections
4. **Generating reports** - Produces both terminal and HTML reports showing where reflections were found

## Architecture & Design Decisions

### PayloadGenerator Class

The `PayloadGenerator` class is the core of context-aware payload generation. It recognizes that browser parsing rules differ significantly based on where user input appears in the HTML/JS context.

**Key Design Principle**: *Each context requires different escaping/evasion techniques*

```python
class InjectionContext(Enum):
    ATTRIBUTE_NAME    # <tag X=value>
    ATTRIBUTE_VALUE   # <tag attr="X">
    TAG_NAME         # <X attr=value>
    TEXT_NODE        # <tag>X</tag>
    JS_STRING        # var x = 'X';
    JS_CODE          # eval(X);
    HTML_COMMENT     # <!-- X -->
```

**Payload Strategy per Context**:

- **Attribute Name** (`<tag PAYLOAD=value>`): Payload becomes an attribute. Succeeds by breaking out of previous attribute and injecting new event handlers like `xss onload=alert('xss')`.

- **Attribute Value** (`<tag attr="PAYLOAD"`): Breaks out of quoted value with quote + event handler pattern: `" onload=alert("xss") x="`.

- **Tag Name** (`<PAYLOAD attr=value>`): Injects dangerous tags like `img`, `svg`, `script` with inline handlers.

- **Text Node** (`<tag>PAYLOAD</tag>`): Directly injects HTML tags since we're in text content area.

- **JavaScript String** (`var x = 'PAYLOAD'`): Breaks out of string with quote and injects JavaScript code: `';alert('xss');//`.

- **JavaScript Code** (`eval(PAYLOAD)`): Direct code injection like `alert('xss')`.

- **HTML Comment** (`<!-- PAYLOAD -->`): Breaks comment syntax and injects new tags: `--><img src=x onerror=alert('xss')><!--`.

### Reflection Detection Strategy

The scanner uses **multi-layered detection**:

1. **Exact substring match**: Checks if payload appears exactly in response
2. **Keyword threshold matching**: If exact match fails, checks if ≥70% of payload keywords appear in response (handles cases where payload is HTML-encoded, split across tags, or partially filtered)

This approach balances false positives and false negatives while remaining WAF-bypass aware.

### Scanner Architecture

- **XSSScanner class**: Orchestrates scanning with HTTP request handling, parameter injection, and parallel execution
- **Threading-based parallelization**: Default 5 workers (configurable) for concurrent scanning across parameters and contexts
- **Request abstraction**: Handles both GET and POST, with support for custom headers and cookies

### Reporter Architecture

- **ReflectionReporter class**: Generates both terminal and HTML reports
- **Terminal output**: Color-aware formatted tables showing reflections grouped by parameter and context
- **HTML output**: Responsive dashboard with scan metadata, summary statistics, and detailed result cards

## Supported Injection Contexts (≥3 required, 7 implemented)

✅ **attribute_name** - Attribute name injection (hard requirement)
✅ **attribute_value** - Attribute value injection
✅ **tag_name** - Tag name injection
✅ **text_node** - Text node injection
✅ **js_string** - JavaScript string injection
✅ **js_code** - JavaScript code injection
✅ **html_comment** - HTML comment injection

## Features

### Core (Hard Requirements - All Implemented)

- ✅ Python-based implementation
- ✅ `PayloadGenerator` class with context-aware payload generation
- ✅ HTTP reflection detection via substring matching
- ✅ GET and POST support
- ✅ HTML and terminal report generation
- ✅ ≥3 injection contexts including attribute-name

### Advanced (Nice-to-Have - Partially Implemented)

- ✅ Parallel scanning with threading
- ✅ Custom headers and cookies support
- ✅ Payload randomization for WAF bypass
- ⚠️ Context auto-detection (basic - detects by common parameter names)
- ⚠️ JSON-body scanning (partial support via POST data)

## Installation

### Prerequisites

- Python 3.7+
- pip (Python package manager)

### Setup

```bash
# Clone or download the project
cd xss-scanner

# Install dependencies
pip install -r requirements.txt

# Verify installation
python main.py --help
```

## Usage

### Basic Usage

```bash
# Scan a single parameter via GET
python main.py -u "http://target.com/search?q=test" -p "q"

# Scan multiple parameters
python main.py -u "http://target.com/search" -p "q,search,query" --method GET

# Scan via POST
python main.py -u "http://target.com/form" -p "username,email" --method POST

# Generate HTML report
python main.py -u "http://target.com/search" -p "q" --html-report report.html
```

### Advanced Options

```bash
# Verbose output with custom headers
python main.py \
  -u "http://api.target.com/search" \
  -p "q" \
  --headers "Authorization: Bearer token123, X-API-Key: secret" \
  --cookies "session=abc123" \
  -v

# Specific contexts only (faster scanning)
python main.py \
  -u "http://target.com/search" \
  -p "q" \
  --contexts attribute_value,text_node

# Fast scanning: reduced timeout, more workers, no SSL verification
python main.py \
  -u "https://target.com/search" \
  -p "q" \
  --timeout 5 \
  --workers 10 \
  --no-ssl-verify

# Disable randomization (for testing/reproducibility)
python main.py \
  -u "http://target.com/search" \
  -p "q" \
  --no-randomize

# Full scan with everything
python main.py \
  -u "http://target.com/search" \
  -p "q,search,query" \
  --method GET \
  --timeout 15 \
  --workers 8 \
  --html-report results.html \
  --terminal-report \
  --headers "User-Agent: Mozilla/5.0" \
  -v
```

### Command-Line Arguments

```
Required:
  -u, --url              Target URL to scan
  -p, --parameters       Comma-separated parameter names

Optional:
  --method {GET,POST}    HTTP method (default: GET)
  --timeout SECONDS      Request timeout (default: 10)
  --workers N            Parallel threads (default: 5)
  --headers STRING       Custom headers (format: "Key1: val1, Key2: val2")
  --cookies STRING       Cookies (format: "name1=val1; name2=val2")
  --contexts LIST        Injection contexts to test
                        (default: all)
                        Available: attribute_name, attribute_value, tag_name,
                                  text_node, js_string, js_code, html_comment
  --no-randomize         Disable payload randomization
  --no-ssl-verify        Skip SSL certificate verification
  --html-report FILE     Save HTML report to file
  --terminal-report      Print terminal report (default)
  -v, --verbose          Verbose output
```

## Testing with Included Test Server

A vulnerable test server is included for demonstration purposes.

### Installation

```bash
pip install flask
```

### Running Tests

**Terminal 1 - Start the test server:**
```bash
python test_server.py
# Output: * Running on http://127.0.0.1:5000/
```

**Terminal 2 - Run the scanner:**
```bash
# Basic scan
python main.py -u "http://localhost:5000/search" -p "q" -v

# Scan all endpoints
python main.py \
  -u "http://localhost:5000/" \
  -p "q,name,tag,input,msg" \
  --html-report test_report.html \
  -v

# Scan specific context
python main.py \
  -u "http://localhost:5000/search" \
  -p "q" \
  --contexts text_node \
  -v
```

**Expected Results**:
- The test server has intentional XSS vulnerabilities in 6 different contexts
- The scanner should detect reflections in all vulnerable endpoints
- HTML report will show detailed findings with payload information

## Report Format

### Terminal Report

```
================================================================================
REFLECTED XSS SCAN REPORT
================================================================================

Scan Date:     2025-11-26 14:32:10
Target URL:    http://localhost:5000/search
Scan Time:     2.45 seconds

[!] 3 reflection(s) detected:

  [1] Parameter: q
      ──────────────────────────────────────────────────────────────────────
      Context: text_node
        Method:  GET
        Payload: <img src=x onerror=alert('xss1a2b')>
      
      Context: attribute_value
        Method:  GET
        Payload: " onload=alert("xssqwer") x="

================================================================================
END OF REPORT
================================================================================
```

### HTML Report

An interactive HTML report with:
- Scan metadata (date, URL, duration)
- Summary cards (total reflections, affected parameters, contexts)
- Detailed findings grouped by parameter and context
- Responsive design with color-coded indicators
- Payload details with syntax highlighting

## Code Quality & Design Choices

### Maintainability

- **Clear separation of concerns**: `PayloadGenerator` (payload logic), `XSSScanner` (HTTP logic), `ReflectionReporter` (report logic)
- **Enum-based contexts**: Type-safe context handling prevents string errors
- **Documentation**: Comprehensive docstrings explaining design decisions
- **Modular functions**: Each method has single responsibility

### Performance

- **Parallel scanning**: Threading enables concurrent testing across parameters/contexts
- **Early termination**: Stops testing payloads for a param+context pair after first success
- **Configurable timeout**: Prevents hanging on slow/unresponsive targets
- **Request pooling**: Reuses HTTP connection pools via requests library

### Security

- **SSL verification**: Enabled by default, opt-out available
- **Custom headers/cookies**: Support for authenticated testing
- **No credentials in output**: Reports don't leak sensitive data
- **Safe HTML escaping**: HTML report properly escapes all user-controlled data

### Robustness

- **Error handling**: Graceful degradation on network errors
- **Partial reflection detection**: Handles cases where payload is modified/encoded
- **Threading safety**: Thread-safe result collection via list append (atomic in Python GIL)

## Assumptions & Limitations

### Assumptions

1. **Substring matching is sufficient**: We assume that exact or near-exact reflection of the payload in HTTP response indicates vulnerability. This works for unfiltered/minimally-filtered targets but may miss WAF-filtered cases.

2. **No JavaScript execution**: The scanner does not execute JavaScript or render HTML/JavaScript contexts in a browser. Detections are based on source code reflection only. This may miss DOM-based XSS but correctly identifies Reflected XSS in HTTP responses.

3. **Standard HTTP requests**: Assumes targets accept standard HTTP requests with common headers. Custom authentication (OAuth, JWT in headers) is supported; API-key style auth is supported.

4. **Single target testing**: Each scan targets one URL with its parameters. No multi-page crawling or discovery.

### Limitations

1. **No browser rendering**: DOM-based XSS in JavaScript is not detected (only Reflected XSS in HTTP responses)

2. **Simple reflection detection**: Uses substring/keyword matching, not semantic HTML/JS parsing. May miss encoded reflections or highly obfuscated payloads.

3. **No WAF/IDS evasion**: Payload randomization helps with basic caching but advanced evasion techniques (DNS tunneling, time-based encoding, etc.) are not implemented.

4. **Single threading model**: Threading for parallel scanning across parameters, not for concurrent payloads on single parameter (would be redundant).

5. **No context auto-detection**: Contexts must be manually specified or all tested. Could be enhanced with heuristics based on parameter name patterns.

## Example: Understanding PayloadGenerator Logic

Let's trace how `PayloadGenerator` handles the **attribute-name context**:

```python
# User provides: "q" parameter with user input "xss onload=alert('xss')"
# HTML: <input value="test" PAYLOAD />
# Expected injection: <input value="test" xss onload=alert('xss') />

# PayloadGenerator.generate_payloads(ATTRIBUTE_NAME):
# Returns list: [
#     "xss1a2b onload=alert('xss')",
#     "xss1a2b onerror=alert('xss')",
#     "onclick1a2b=alert('xss')",
#     "onfocus1a2b=alert('xss') autofocus",
# ]

# Scanner injects first payload into "q" parameter
# HTTP response: <input value="test" xss1a2b onload=alert('xss') />
# Reflection check: "xss1a2b onload=alert('xss')" found in response → VULNERABLE
```

## Reflection Detection Walkthrough

**Example 1: Exact Match (Text Node)**
```
Payload: <img src=x onerror=alert('xssabc')>
Response: <p>You searched for: <img src=x onerror=alert('xssabc')></p>
Result: ✓ Found (exact substring match)
```

**Example 2: Partial Match (Attribute Value with Encoding)**
```
Payload: " onclick=alert('xss') x="
Response: <input value="&quot; onclick=alert(&#39;xss&#39;) x=&quot;" />
Partial keywords: "onclick", "alert", "xss" detected in response
Result: ✓ Found (70% threshold met)
```

**Example 3: No Match (Filtered)**
```
Payload: <img src=x onerror=alert('xss')>
Response: <p>You searched for: (blocked by WAF)</p>
Result: ✗ Not found
```

## Time Spent

- Project setup & architecture design: 30 minutes
- PayloadGenerator implementation: 45 minutes
- XSSScanner implementation: 50 minutes
- ReflectionReporter (HTML + Terminal): 40 minutes
- CLI interface & argument parsing: 30 minutes
- Test server creation: 25 minutes
- Documentation (README, docstrings): 40 minutes
- Testing & refinement: 20 minutes

**Total: ~4.5 hours**

## Future Enhancements

1. **DOM-based XSS detection**: Integrate headless browser (Selenium/Playwright) for JavaScript execution
2. **Smart context detection**: Analyze HTML structure to auto-detect injection context
3. **WAF detection & bypass**: Identify and attempt to bypass common WAF signatures
4. **Advanced encoding support**: Handle URL-encoding, HTML entities, Unicode escapes
5. **Crawling mode**: Automatically discover parameters across multiple pages
6. **False positive reduction**: WHOIS verification or callback-based confirmation
7. **Output formats**: Support for JSON, XML, SARIF for integration with other tools

## License

Educational use only. Do not use on targets you don't have permission to test.

## Disclaimer

This tool is provided for authorized security testing and educational purposes only. Unauthorized testing of computer systems is illegal. Always obtain written permission before testing any system you don't own.
