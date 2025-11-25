"""
Test Server: A simple Flask app with intentional XSS vulnerabilities for testing.

This server has multiple XSS injection points across different contexts to
demonstrate the scanner's capabilities.

Run with: python test_server.py
Then scan with: python main.py -u "http://localhost:5000/search" -p "q"
"""

from flask import Flask, request, render_template_string
import sys
import os

app = Flask(__name__)

# HTML templates with intentional XSS vulnerabilities in various contexts

# Vulnerability 1: Text node context
SEARCH_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Search Results</title>
</head>
<body>
    <h1>Search Results</h1>
    <p>You searched for: {{ query }}</p>
    <p>Found 0 results.</p>
</body>
</html>
"""

# Vulnerability 2: Attribute value context
ATTRIBUTE_VALUE_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Form Page</title>
</head>
<body>
    <h1>Search Form</h1>
    <form method="GET">
        <input type="text" name="q" value="{{ query }}" />
        <input type="submit" value="Search" />
    </form>
</body>
</html>
"""

# Vulnerability 3: Attribute name context (challenging)
ATTRIBUTE_NAME_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Dynamic Attributes</title>
</head>
<body>
    <h1>Dynamic Content</h1>
    <div {{ attr_name }}="test">
        Content here
    </div>
    <p>Attribute was: {{ attr_name }}</p>
</body>
</html>
"""

# Vulnerability 4: Tag name context
TAG_NAME_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Dynamic Tags</title>
</head>
<body>
    <h1>Dynamic Content</h1>
    <{{ tag_name }} id="content">
        This is dynamic content
    </{{ tag_name }}>
</body>
</html>
"""

# Vulnerability 5: JavaScript string context
JS_STRING_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>JavaScript Page</title>
    <script>
        var userInput = '{{ user_input }}';
        console.log('User input: ' + userInput);
    </script>
</head>
<body>
    <h1>JavaScript Test</h1>
    <p>Check the console for output.</p>
</body>
</html>
"""

# Vulnerability 6: HTML comment context
COMMENT_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Comment Test</title>
</head>
<body>
    <h1>Comment Injection Test</h1>
    <!-- User comment: {{ comment }} -->
    <p>Comments are not visible.</p>
</body>
</html>
"""


@app.route('/')
def index():
    """Home page with links to vulnerable endpoints."""
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>XSS Test Server</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 40px; }
            a { display: block; margin: 10px 0; color: blue; text-decoration: none; }
            a:hover { text-decoration: underline; }
            .endpoint { background: #f0f0f0; padding: 10px; margin: 10px 0; border-radius: 5px; }
            code { background: #eee; padding: 2px 5px; }
        </style>
    </head>
    <body>
        <h1>🔴 XSS Vulnerable Test Server</h1>
        <p>This server intentionally contains XSS vulnerabilities for testing purposes.</p>
        
        <h2>Vulnerable Endpoints:</h2>
        
        <div class="endpoint">
            <strong>1. Text Node Injection:</strong><br>
            <a href="/search?q=test">GET /search?q=test</a>
            <p>Parameter <code>q</code> is reflected in text content.</p>
        </div>
        
        <div class="endpoint">
            <strong>2. Attribute Value Injection:</strong><br>
            <a href="/form?q=test">GET /form?q=test</a>
            <p>Parameter <code>q</code> is reflected as attribute value.</p>
        </div>
        
        <div class="endpoint">
            <strong>3. Attribute Name Injection:</strong><br>
            <a href="/attr?name=test">GET /attr?name=test</a>
            <p>Parameter <code>name</code> becomes an attribute name.</p>
        </div>
        
        <div class="endpoint">
            <strong>4. Tag Name Injection:</strong><br>
            <a href="/tag?tag=div">GET /tag?tag=div</a>
            <p>Parameter <code>tag</code> becomes a tag name.</p>
        </div>
        
        <div class="endpoint">
            <strong>5. JavaScript String Injection:</strong><br>
            <a href="/js?input=test">GET /js?input=test</a>
            <p>Parameter <code>input</code> is reflected in JavaScript string.</p>
        </div>
        
        <div class="endpoint">
            <strong>6. HTML Comment Injection:</strong><br>
            <a href="/comment?msg=test">GET /comment?msg=test</a>
            <p>Parameter <code>msg</code> is reflected in HTML comment.</p>
        </div>
        
        <hr>
        <h2>Scanner Command Examples:</h2>
        <pre>
# Scan all endpoints
python main.py -u "http://localhost:5000/search" -p "q" -v

# Scan with HTML report
python main.py -u "http://localhost:5000/search" -p "q" --html-report report.html

# Scan multiple parameters
python main.py -u "http://localhost:5000/" -p "q,name,tag,input,msg" -v

# Scan with specific contexts
python main.py -u "http://localhost:5000/search" -p "q" --contexts text_node,attribute_value
        </pre>
    </body>
    </html>
    """
    return html


@app.route('/search')
def search():
    """Text node injection vulnerability."""
    query = request.args.get('q', 'nothing')
    try:
        return render_template_string(SEARCH_TEMPLATE, query=query)
    except Exception as e:
        return f"<h1>Error</h1><p>{str(e)}</p>", 500


@app.route('/form')
def form():
    """Attribute value injection vulnerability."""
    query = request.args.get('q', '')
    try:
        return render_template_string(ATTRIBUTE_VALUE_TEMPLATE, query=query)
    except Exception as e:
        return f"<h1>Error</h1><p>{str(e)}</p>", 500


@app.route('/attr')
def attr():
    """Attribute name injection vulnerability."""
    attr_name = request.args.get('name', 'data-value')
    try:
        return render_template_string(ATTRIBUTE_NAME_TEMPLATE, attr_name=attr_name)
    except Exception as e:
        return f"<h1>Error</h1><p>{str(e)}</p>", 500


@app.route('/tag')
def tag():
    """Tag name injection vulnerability."""
    tag_name = request.args.get('tag', 'div')
    try:
        return render_template_string(TAG_NAME_TEMPLATE, tag_name=tag_name)
    except Exception as e:
        return f"<h1>Error</h1><p>{str(e)}</p>", 500


@app.route('/js')
def js():
    """JavaScript string injection vulnerability."""
    user_input = request.args.get('input', '')
    try:
        return render_template_string(JS_STRING_TEMPLATE, user_input=user_input)
    except Exception as e:
        return f"<h1>Error</h1><p>{str(e)}</p>", 500


@app.route('/comment')
def comment():
    """HTML comment injection vulnerability."""
    comment = request.args.get('msg', '')
    try:
        return render_template_string(COMMENT_TEMPLATE, comment=comment)
    except Exception as e:
        return f"<h1>Error</h1><p>{str(e)}</p>", 500


@app.route('/form', methods=['POST'])
def form_post():
    """POST form endpoint."""
    query = request.form.get('q', '')
    try:
        return render_template_string(ATTRIBUTE_VALUE_TEMPLATE, query=query)
    except Exception as e:
        return f"<h1>Error</h1><p>{str(e)}</p>", 500


if __name__ == '__main__':
    # Check if Flask is installed
    print("[*] Starting XSS Test Server...")
    print("[*] Server running at: http://localhost:5000")
    print("[*] Press Ctrl+C to stop\n")
    
    try:
        app.run(debug=False, host='127.0.0.1', port=5000)
    except KeyboardInterrupt:
        print("\n[*] Server stopped")
        sys.exit(0)
