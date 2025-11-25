"""
Reporter: Generates reflection reports in HTML and terminal formats.

Produces readable reports showing where XSS reflections were detected,
which payloads succeeded, and in what context.
"""

from typing import List, Dict
from datetime import datetime
from scanner import ReflectionResult


class ReflectionReporter:
    """Generates formatted reports of XSS scan results."""
    
    def __init__(self, scan_url: str, scan_time: float = 0):
        """
        Initialize the reporter.
        
        Args:
            scan_url: The URL that was scanned.
            scan_time: Elapsed time in seconds.
        """
        self.scan_url = scan_url
        self.scan_time = scan_time
        self.timestamp = datetime.now()
    
    def generate_terminal_report(self, results: List[ReflectionResult]) -> str:
        """
        Generate a human-readable terminal report.
        
        Args:
            results: List of ReflectionResult objects.
            
        Returns:
            Formatted string suitable for terminal display.
        """
        lines = []
        lines.append("=" * 80)
        lines.append("REFLECTED XSS SCAN REPORT")
        lines.append("=" * 80)
        lines.append("")
        lines.append(f"Scan Date:     {self.timestamp.strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append(f"Target URL:    {self.scan_url}")
        lines.append(f"Scan Time:     {self.scan_time:.2f} seconds")
        lines.append("")
        
        if not results:
            lines.append("[+] No reflections detected.")
            lines.append("")
        else:
            lines.append(f"[!] {len(results)} reflection(s) detected:\n")
            
            # Group by parameter
            by_param = self._group_by_parameter(results)
            
            for param_idx, (param, param_results) in enumerate(by_param.items(), 1):
                lines.append(f"  [{param_idx}] Parameter: {param}")
                lines.append("      " + "-" * 70)
                
                # Group by context
                by_context = self._group_by_context(param_results)
                
                for ctx_idx, (context, ctx_results) in enumerate(by_context.items(), 1):
                    lines.append(f"      Context: {context}")
                    
                    for result in ctx_results:
                        lines.append(f"        Method:  {result.method}")
                        lines.append(f"        Payload: {result.payload[:70]}")
                        if len(result.payload) > 70:
                            lines.append(f"                 {result.payload[70:140]}")
                    
                    lines.append("")
        
        lines.append("=" * 80)
        lines.append("END OF REPORT")
        lines.append("=" * 80)
        
        return "\n".join(lines)
    
    def generate_html_report(self, results: List[ReflectionResult]) -> str:
        """
        Generate an HTML report.
        
        Args:
            results: List of ReflectionResult objects.
            
        Returns:
            HTML string ready to be written to a file.
        """
        html_parts = []
        
        # HTML header
        html_parts.append("""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>XSS Scan Report</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Oxygen-Sans, Ubuntu, Cantarell, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        
        .container {
            max-width: 1000px;
            margin: 0 auto;
            background: white;
            border-radius: 10px;
            box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
            overflow: hidden;
        }
        
        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 40px;
            text-align: center;
        }
        
        .header h1 {
            font-size: 32px;
            margin-bottom: 10px;
        }
        
        .header p {
            font-size: 14px;
            opacity: 0.9;
        }
        
        .content {
            padding: 40px;
        }
        
        .summary {
            background: #f5f5f5;
            padding: 20px;
            border-radius: 5px;
            margin-bottom: 30px;
            display: grid;
            grid-template-columns: 1fr 1fr 1fr;
            gap: 20px;
        }
        
        .summary-item {
            text-align: center;
        }
        
        .summary-item .label {
            font-size: 12px;
            color: #666;
            text-transform: uppercase;
            letter-spacing: 1px;
        }
        
        .summary-item .value {
            font-size: 28px;
            font-weight: bold;
            color: #667eea;
            margin-top: 5px;
        }
        
        .meta {
            font-size: 13px;
            color: #666;
            margin-bottom: 30px;
            line-height: 1.8;
        }
        
        .meta strong {
            color: #333;
        }
        
        .results {
            margin-top: 30px;
        }
        
        .result-group {
            margin-bottom: 30px;
            border: 1px solid #ddd;
            border-radius: 5px;
            overflow: hidden;
        }
        
        .result-header {
            background: #667eea;
            color: white;
            padding: 15px 20px;
            font-weight: bold;
            font-size: 14px;
        }
        
        .result-item {
            padding: 20px;
            border-bottom: 1px solid #eee;
        }
        
        .result-item:last-child {
            border-bottom: none;
        }
        
        .reflection {
            background: #fff3cd;
            border: 1px solid #ffc107;
            border-radius: 3px;
            padding: 12px;
            margin-top: 10px;
            font-size: 12px;
            overflow-x: auto;
        }
        
        .reflection code {
            font-family: "Courier New", monospace;
            background: #f8f9fa;
            padding: 2px 4px;
            border-radius: 2px;
        }
        
        .info {
            display: flex;
            gap: 30px;
            margin-top: 10px;
            flex-wrap: wrap;
        }
        
        .info-line {
            font-size: 13px;
            color: #555;
        }
        
        .info-line strong {
            color: #333;
            min-width: 80px;
            display: inline-block;
        }
        
        .badge {
            display: inline-block;
            background: #667eea;
            color: white;
            padding: 3px 8px;
            border-radius: 3px;
            font-size: 11px;
            font-weight: bold;
            margin-right: 5px;
        }
        
        .no-results {
            text-align: center;
            padding: 40px;
            color: #666;
            background: #f9f9f9;
            border-radius: 5px;
            border: 2px dashed #ddd;
        }
        
        .no-results h2 {
            color: #333;
            margin-bottom: 10px;
        }
        
        .footer {
            background: #f5f5f5;
            padding: 20px 40px;
            text-align: center;
            font-size: 12px;
            color: #666;
            border-top: 1px solid #ddd;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🔒 XSS Vulnerability Scan Report</h1>
            <p>Reflected XSS Detection Results</p>
        </div>
        
        <div class="content">
""")
        
        # Metadata section
        html_parts.append(f"""
            <div class="meta">
                <strong>Scan Date:</strong> {self.timestamp.strftime('%Y-%m-%d %H:%M:%S')}<br>
                <strong>Target URL:</strong> {self._html_escape(self.scan_url)}<br>
                <strong>Scan Duration:</strong> {self.scan_time:.2f} seconds
            </div>
""")
        
        # Summary section
        summary = self._get_summary(results)
        html_parts.append(f"""
            <div class="summary">
                <div class="summary-item">
                    <div class="label">Reflections Found</div>
                    <div class="value">{summary['total']}</div>
                </div>
                <div class="summary-item">
                    <div class="label">Parameters Affected</div>
                    <div class="value">{summary['params']}</div>
                </div>
                <div class="summary-item">
                    <div class="label">Contexts</div>
                    <div class="value">{summary['contexts']}</div>
                </div>
            </div>
""")
        
        # Results section
        if not results:
            html_parts.append("""
            <div class="no-results">
                <h2>✓ No Reflections Detected</h2>
                <p>The scan completed without finding reflected XSS vulnerabilities.</p>
            </div>
""")
        else:
            html_parts.append("<div class=\"results\">")
            
            by_param = self._group_by_parameter(results)
            for param, param_results in by_param.items():
                by_context = self._group_by_context(param_results)
                
                for context, ctx_results in by_context.items():
                    html_parts.append(f'<div class="result-group">')
                    html_parts.append(
                        f'<div class="result-header">'
                        f'Parameter: <span class="badge">{self._html_escape(param)}</span> '
                        f'Context: <span class="badge">{self._html_escape(context)}</span>'
                        f'</div>'
                    )
                    
                    for result in ctx_results:
                        html_parts.append(f'<div class="result-item">')
                        html_parts.append(f'<div class="info">')
                        html_parts.append(
                            f'<div class="info-line"><strong>Method:</strong> {result.method}</div>'
                        )
                        html_parts.append(
                            f'<div class="info-line"><strong>Time:</strong> {datetime.fromtimestamp(result.timestamp).strftime("%H:%M:%S")}</div>'
                        )
                        html_parts.append(f'</div>')
                        html_parts.append(
                            f'<div class="reflection"><code>{self._html_escape(result.payload)}</code></div>'
                        )
                        html_parts.append(f'</div>')
                    
                    html_parts.append('</div>')
            
            html_parts.append("</div>")
        
        # Footer
        html_parts.append("""
        </div>
        
        <div class="footer">
            Generated by XSS Scanner | Report generated at """ + self.timestamp.strftime('%Y-%m-%d %H:%M:%S') + """
        </div>
    </div>
</body>
</html>
""")
        
        return "".join(html_parts)
    
    @staticmethod
    def _html_escape(text: str) -> str:
        """Escape HTML special characters."""
        return (
            text.replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
            .replace('"', "&quot;")
            .replace("'", "&#39;")
        )
    
    @staticmethod
    def _group_by_parameter(results: List[ReflectionResult]) -> Dict[str, List[ReflectionResult]]:
        """Group results by parameter name."""
        grouped = {}
        for result in results:
            if result.parameter not in grouped:
                grouped[result.parameter] = []
            grouped[result.parameter].append(result)
        return grouped
    
    @staticmethod
    def _group_by_context(results: List[ReflectionResult]) -> Dict[str, List[ReflectionResult]]:
        """Group results by context."""
        grouped = {}
        for result in results:
            if result.context not in grouped:
                grouped[result.context] = []
            grouped[result.context].append(result)
        return grouped
    
    @staticmethod
    def _get_summary(results: List[ReflectionResult]) -> Dict:
        """Get summary statistics."""
        contexts = set(r.context for r in results)
        params = set(r.parameter for r in results)
        
        return {
            "total": len(results),
            "contexts": len(contexts),
            "params": len(params),
        }
