"""
XSS Scanner CLI: Command-line interface for the Reflected XSS Scanner.

Usage:
    python main.py -u <url> -p <params> [options]

Example:
    python main.py -u "http://example.com/search" -p "q,search" --method GET
"""

import argparse
import sys
import time
from typing import List, Optional
from scanner import XSSScanner
from payload_generator import InjectionContext
from reporter import ReflectionReporter


def parse_arguments() -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Reflected XSS Scanner - Detect reflected XSS vulnerabilities",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Basic GET scan on 'search' parameter
  python main.py -u "http://example.com/search?q=test" -p "q"

  # Scan multiple parameters with POST
  python main.py -u "http://example.com/form" -p "username,email,comment" --method POST

  # Scan with custom headers and cookies
  python main.py -u "http://example.com/api" -p "input" --headers "X-API-Key: secret" --cookies "session=abc123"

  # Generate HTML report and scan only specific contexts
  python main.py -u "http://example.com/search" -p "q" --html-report report.html --contexts attribute_value,text_node

  # Faster scanning with reduced timeout and more threads
  python main.py -u "http://example.com" -p "param" --timeout 5 --workers 10 --no-ssl-verify
        """
    )
    
    # Required arguments
    parser.add_argument(
        "-u", "--url",
        required=True,
        help="Target URL to scan (e.g., http://example.com/search?q=test)"
    )
    
    parser.add_argument(
        "-p", "--parameters",
        required=True,
        help="Comma-separated list of parameter names to test (e.g., q,search,input)"
    )
    
    # Optional arguments
    parser.add_argument(
        "--method",
        default="GET",
        choices=["GET", "POST"],
        help="HTTP method to use (default: GET)"
    )
    
    parser.add_argument(
        "--timeout",
        type=int,
        default=10,
        help="HTTP request timeout in seconds (default: 10)"
    )
    
    parser.add_argument(
        "--workers",
        type=int,
        default=5,
        help="Number of parallel threads (default: 5)"
    )
    
    parser.add_argument(
        "--headers",
        type=str,
        help="Custom headers (format: 'Header1: value1, Header2: value2')"
    )
    
    parser.add_argument(
        "--cookies",
        type=str,
        help="Cookies (format: 'name1=value1; name2=value2')"
    )
    
    parser.add_argument(
        "--contexts",
        type=str,
        help="Comma-separated list of contexts to test (default: all). "
             "Available: attribute_name, attribute_value, tag_name, text_node, js_string, js_code, html_comment"
    )
    
    parser.add_argument(
        "--no-randomize",
        action="store_true",
        help="Disable payload randomization (may be filtered by WAF)"
    )
    
    parser.add_argument(
        "--no-ssl-verify",
        action="store_true",
        help="Disable SSL certificate verification"
    )
    
    parser.add_argument(
        "--terminal-report",
        action="store_true",
        help="Print report to terminal (default behavior)"
    )
    
    parser.add_argument(
        "--html-report",
        type=str,
        help="Generate HTML report and save to specified file"
    )
    
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Enable verbose output"
    )
    
    return parser.parse_args()


def parse_headers(header_str: Optional[str]) -> dict:
    """Parse custom headers from string format."""
    if not header_str:
        return {}
    
    headers = {}
    pairs = header_str.split(",")
    for pair in pairs:
        if ":" not in pair:
            print(f"Warning: Invalid header format: {pair}")
            continue
        key, value = pair.split(":", 1)
        headers[key.strip()] = value.strip()
    
    return headers


def parse_cookies(cookie_str: Optional[str]) -> dict:
    """Parse cookies from string format."""
    if not cookie_str:
        return {}
    
    cookies = {}
    pairs = cookie_str.split(";")
    for pair in pairs:
        pair = pair.strip()
        if "=" not in pair:
            print(f"Warning: Invalid cookie format: {pair}")
            continue
        key, value = pair.split("=", 1)
        cookies[key.strip()] = value.strip()
    
    return cookies


def parse_contexts(context_str: Optional[str]) -> List[InjectionContext]:
    """Parse context names from string format."""
    if not context_str:
        return None  # Use all contexts
    
    context_names = [c.strip() for c in context_str.split(",")]
    contexts = []
    
    for name in context_names:
        try:
            context = InjectionContext(name)
            contexts.append(context)
        except ValueError:
            print(f"Warning: Unknown context '{name}', skipping")
    
    if not contexts:
        print("Error: No valid contexts specified")
        sys.exit(1)
    
    return contexts


def print_banner():
    """Print ASCII art banner."""
    banner = r"""
    __  ___________    ______                                 
   / / / / ___/ ___/   / ____/_____ ____  ____  ___  _______ 
  / /_/ /\__ \\_  \   / /   / ___/ __ `/ __ \/ __ \/ ___/ _ \
 / __  /___/ / __/   / /___/ /  / /_/ / / / / /_/ / /  /  __/
/_/ /_//____/____/    \____/_/   \__,_/_/ /_/\____/_/   \___/ 
                                                               
    Reflected XSS Scanner | Python Edition
    """
    print(banner)


def main():
    """Main entry point."""
    print_banner()
    
    args = parse_arguments()
    
    # Parse arguments
    url = args.url
    params = [p.strip() for p in args.parameters.split(",")]
    headers = parse_headers(args.headers)
    cookies = parse_cookies(args.cookies)
    contexts = parse_contexts(args.contexts)
    
    if args.verbose:
        print(f"[*] Target URL: {url}")
        print(f"[*] Parameters: {', '.join(params)}")
        print(f"[*] Method: {args.method}")
        print(f"[*] Timeout: {args.timeout}s")
        print(f"[*] Workers: {args.workers}")
        if contexts:
            print(f"[*] Contexts: {', '.join(c.value for c in contexts)}")
        print()
    
    # Initialize scanner
    scanner = XSSScanner(
        timeout=args.timeout,
        verify_ssl=not args.no_ssl_verify,
        headers=headers,
        cookies=cookies,
        randomize_payloads=not args.no_randomize,
        max_workers=args.workers
    )
    
    # Run scan
    print("[*] Starting scan...")
    start_time = time.time()
    
    results = scanner.scan_url(
        url=url,
        parameters=params,
        contexts=contexts,
        method=args.method
    )
    
    elapsed = time.time() - start_time
    
    # Generate reports
    reporter = ReflectionReporter(url, elapsed)
    
    # Terminal report (always shown unless explicitly disabled)
    if args.terminal_report or not args.html_report:
        terminal_report = reporter.generate_terminal_report(results)
        print("\n" + terminal_report)
    
    # HTML report (if requested)
    if args.html_report:
        html_report = reporter.generate_html_report(results)
        try:
            with open(args.html_report, "w", encoding="utf-8") as f:
                f.write(html_report)
            print(f"\n[+] HTML report saved to: {args.html_report}")
        except Exception as e:
            print(f"\n[-] Error saving HTML report: {e}")
    
    # Summary
    summary = scanner.get_summary()
    print("\n[*] Scan Summary:")
    print(f"    Total reflections: {summary['total_reflections']}")
    print(f"    Parameters tested: {len(params)}")
    print(f"    Contexts tested: {len(contexts) if contexts else 'All'}")
    print(f"    Scan completed in: {elapsed:.2f}s")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n[!] Scan interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n[!] Fatal error: {e}")
        if sys.argv and "-v" in sys.argv or "--verbose" in sys.argv:
            import traceback
            traceback.print_exc()
        sys.exit(1)
