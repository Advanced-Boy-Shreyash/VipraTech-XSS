"""
Example: Demonstrating PayloadGenerator and Scanner functionality.

This script shows how to use the scanner components directly in Python code.
"""

from payload_generator import PayloadGenerator, InjectionContext
from scanner import ReflectionResult
from reporter import ReflectionReporter
import time

def example_payload_generator():
    """Demonstrate PayloadGenerator usage."""
    print("=" * 80)
    print("EXAMPLE 1: PayloadGenerator")
    print("=" * 80)
    
    pg = PayloadGenerator(randomize=False)
    
    # Show payloads for attribute-name context (hard requirement)
    print("\n[*] Attribute Name Context Payloads:")
    payloads = pg.generate_payloads(InjectionContext.ATTRIBUTE_NAME)
    for i, payload in enumerate(payloads, 1):
        print(f"    {i}. {payload}")
    
    # Show payloads for attribute-value context
    print("\n[*] Attribute Value Context Payloads:")
    payloads = pg.generate_payloads(InjectionContext.ATTRIBUTE_VALUE)
    for i, payload in enumerate(payloads[:3], 1):  # Show first 3
        print(f"    {i}. {payload}")
    
    # Show payloads for text-node context
    print("\n[*] Text Node Context Payloads:")
    payloads = pg.generate_payloads(InjectionContext.TEXT_NODE)
    for i, payload in enumerate(payloads[:3], 1):
        print(f"    {i}. {payload}")
    
    print()


def example_reflection_result():
    """Demonstrate ReflectionResult creation."""
    print("=" * 80)
    print("EXAMPLE 2: Reflection Results")
    print("=" * 80)
    
    # Create sample results
    results = [
        ReflectionResult(
            url="http://example.com/search",
            parameter="q",
            payload="<img src=x onerror=alert('xss')>",
            context="text_node",
            method="GET"
        ),
        ReflectionResult(
            url="http://example.com/search",
            parameter="q",
            payload='" onload=alert("xss") x="',
            context="attribute_value",
            method="GET"
        ),
        ReflectionResult(
            url="http://example.com/search",
            parameter="q",
            payload="xss onload=alert('xss')",
            context="attribute_name",
            method="GET"
        ),
    ]
    
    print(f"\n[*] Found {len(results)} reflections:\n")
    for i, result in enumerate(results, 1):
        print(f"    {i}. {result}")
    
    print()


def example_reporter():
    """Demonstrate Reporter functionality."""
    print("=" * 80)
    print("EXAMPLE 3: Report Generation")
    print("=" * 80)
    
    # Create sample results
    results = [
        ReflectionResult(
            url="http://localhost:5000/search",
            parameter="q",
            payload="<img src=x onerror=alert('xss')>",
            context="text_node",
            method="GET"
        ),
        ReflectionResult(
            url="http://localhost:5000/search",
            parameter="q",
            payload='" onload=alert("xss") x="',
            context="attribute_value",
            method="GET"
        ),
    ]
    
    # Create reporter
    reporter = ReflectionReporter(
        scan_url="http://localhost:5000/search",
        scan_time=2.34
    )
    
    # Generate terminal report
    print("\n[*] Terminal Report Preview:\n")
    terminal_report = reporter.generate_terminal_report(results)
    # Show first 40 lines
    lines = terminal_report.split('\n')
    for line in lines[:40]:
        print(line)
    print("    [... output truncated for brevity ...]")
    
    # Show HTML report was generated
    html_report = reporter.generate_html_report(results)
    print(f"\n[+] HTML report generated ({len(html_report)} bytes)")
    print(f"    Structure includes:")
    print(f"    - Header with scan metadata")
    print(f"    - Summary statistics")
    print(f"    - Detailed findings grouped by parameter and context")
    print(f"    - Responsive design with CSS styling")
    
    print()


def example_contexts():
    """Show all available injection contexts."""
    print("=" * 80)
    print("EXAMPLE 4: Supported Injection Contexts (≥3 required, 7 implemented)")
    print("=" * 80)
    
    contexts = PayloadGenerator.get_all_contexts()
    
    descriptions = {
        "attribute_name": "Attribute name context: <tag X=value>",
        "attribute_value": "Attribute value context: <tag attr=\"X\">",
        "tag_name": "Tag name context: <X attr=value>",
        "text_node": "Text node context: <tag>X</tag>",
        "js_string": "JavaScript string context: var x = 'X';",
        "js_code": "JavaScript code context: eval(X);",
        "html_comment": "HTML comment context: <!-- X -->",
    }
    
    for i, context in enumerate(contexts, 1):
        desc = descriptions.get(context.value, "")
        print(f"\n  {i}. {context.value}")
        print(f"     {desc}")
    
    print()


def main():
    """Run all examples."""
    print("\n")
    print("╔" + "=" * 78 + "╗")
    print("║" + " " * 78 + "║")
    print("║" + "  XSS Scanner - Usage Examples & Demonstrations".center(78) + "║")
    print("║" + " " * 78 + "║")
    print("╚" + "=" * 78 + "╝")
    print()
    
    example_contexts()
    example_payload_generator()
    example_reflection_result()
    example_reporter()
    
    print("=" * 80)
    print("✓ All examples completed successfully")
    print("=" * 80)
    print("\n[*] Next steps:")
    print("    1. Start test server: python test_server.py")
    print("    2. In another terminal, run scanner: python main.py -u 'http://localhost:5000/search' -p 'q' -v")
    print("    3. Generate HTML report: python main.py -u 'http://localhost:5000/search' -p 'q' --html-report report.html")
    print()


if __name__ == "__main__":
    main()
