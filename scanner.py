"""
Scanner: HTTP request-based Reflected XSS detection.

Sends payloads via GET/POST requests and detects if they're reflected
in the response. Supports parallel scanning via threading.
"""

import requests
from typing import List, Dict, Optional, Set, Tuple
from urllib.parse import urlencode, urlparse, parse_qs
import threading
from queue import Queue
import time
from payload_generator import PayloadGenerator, InjectionContext


class ReflectionResult:
    """Represents a detected reflection in HTTP response."""
    
    def __init__(
        self,
        url: str,
        parameter: str,
        payload: str,
        context: str,
        method: str = "GET"
    ):
        self.url = url
        self.parameter = parameter
        self.payload = payload
        self.context = context
        self.method = method
        self.timestamp = time.time()
    
    def __repr__(self) -> str:
        return (
            f"ReflectionResult(url='{self.url}', param='{self.parameter}', "
            f"context='{self.context}', method='{self.method}')"
        )


class XSSScanner:
    """
    Reflected XSS Scanner.
    
    Injects payloads into specified parameters and detects reflections
    in HTTP responses. Supports GET/POST and parallel scanning.
    """
    
    def __init__(
        self,
        timeout: int = 10,
        verify_ssl: bool = True,
        headers: Optional[Dict[str, str]] = None,
        cookies: Optional[Dict[str, str]] = None,
        randomize_payloads: bool = True,
        max_workers: int = 5
    ):
        """
        Initialize the XSSScanner.
        
        Args:
            timeout: HTTP request timeout in seconds.
            verify_ssl: Whether to verify SSL certificates.
            headers: Custom HTTP headers to include.
            cookies: Cookies to include in requests.
            randomize_payloads: Whether to randomize payloads.
            max_workers: Maximum number of parallel threads.
        """
        self.timeout = timeout
        self.verify_ssl = verify_ssl
        self.headers = headers or {}
        self.cookies = cookies or {}
        self.randomize_payloads = randomize_payloads
        self.max_workers = max_workers
        self.payload_generator = PayloadGenerator(randomize=randomize_payloads)
        self.reflections: List[ReflectionResult] = []
    
    def scan_url(
        self,
        url: str,
        parameters: List[str],
        contexts: Optional[List[InjectionContext]] = None,
        method: str = "GET",
        post_data: Optional[Dict[str, str]] = None
    ) -> List[ReflectionResult]:
        """
        Scan a URL for reflected XSS vulnerabilities.
        
        Args:
            url: Target URL to scan.
            parameters: List of parameter names to test.
            contexts: List of injection contexts to test (None = all).
            method: HTTP method ("GET" or "POST").
            post_data: Additional POST data (for POST requests).
            
        Returns:
            List of ReflectionResult objects for detected reflections.
        """
        if contexts is None:
            contexts = PayloadGenerator.get_all_contexts()
        
        self.reflections = []
        scan_tasks: Queue = Queue()
        
        # Build task queue: (url, param, context, method)
        for param in parameters:
            for context in contexts:
                scan_tasks.put((url, param, context, method, post_data))
        
        # Launch worker threads
        workers = []
        for _ in range(min(self.max_workers, scan_tasks.qsize())):
            worker = threading.Thread(target=self._worker, args=(scan_tasks,))
            worker.daemon = True
            worker.start()
            workers.append(worker)
        
        # Wait for all tasks to complete
        scan_tasks.join()
        
        return self.reflections
    
    def _worker(self, task_queue: Queue) -> None:
        """Worker thread for parallel scanning."""
        while True:
            try:
                task = task_queue.get_nowait()
            except:
                break
            
            url, param, context, method, post_data = task
            self._test_parameter(url, param, context, method, post_data)
            task_queue.task_done()
    
    def _test_parameter(
        self,
        url: str,
        parameter: str,
        context: InjectionContext,
        method: str = "GET",
        post_data: Optional[Dict[str, str]] = None
    ) -> None:
        """Test a single parameter with payloads from a specific context."""
        payloads = self.payload_generator.generate_payloads(context)
        
        for payload in payloads:
            try:
                response = self._send_request(
                    url, parameter, payload, method, post_data
                )
                
                if self._check_reflection(response, payload):
                    result = ReflectionResult(
                        url=url,
                        parameter=parameter,
                        payload=payload,
                        context=context.value,
                        method=method
                    )
                    self.reflections.append(result)
                    # Don't test further payloads for this param+context after first success
                    break
            except Exception as e:
                # Log error but continue scanning
                pass
    
    def _send_request(
        self,
        url: str,
        parameter: str,
        payload: str,
        method: str = "GET",
        post_data: Optional[Dict[str, str]] = None
    ) -> requests.Response:
        """
        Send an HTTP request with the payload injected into a parameter.
        
        Args:
            url: Target URL.
            parameter: Parameter name to inject into.
            payload: Payload string to inject.
            method: HTTP method.
            post_data: Additional POST data.
            
        Returns:
            Response object.
        """
        if method.upper() == "POST":
            return self._send_post(url, parameter, payload, post_data)
        else:
            return self._send_get(url, parameter, payload)
    
    def _send_get(self, url: str, parameter: str, payload: str) -> requests.Response:
        """Send a GET request with payload."""
        # Parse URL and add parameter
        parsed = urlparse(url)
        params = parse_qs(parsed.query)
        params[parameter] = [payload]
        
        # Reconstruct query string
        query_string = urlencode(params, doseq=True)
        request_url = f"{parsed.scheme}://{parsed.netloc}{parsed.path}"
        if query_string:
            request_url += f"?{query_string}"
        
        return requests.get(
            request_url,
            headers=self.headers,
            cookies=self.cookies,
            timeout=self.timeout,
            verify=self.verify_ssl
        )
    
    def _send_post(
        self,
        url: str,
        parameter: str,
        payload: str,
        post_data: Optional[Dict[str, str]] = None
    ) -> requests.Response:
        """Send a POST request with payload."""
        data = post_data.copy() if post_data else {}
        data[parameter] = payload
        
        return requests.post(
            url,
            data=data,
            headers=self.headers,
            cookies=self.cookies,
            timeout=self.timeout,
            verify=self.verify_ssl
        )
    
    def _check_reflection(self, response: requests.Response, payload: str) -> bool:
        """
        Check if the payload is reflected in the response.
        
        Uses simple substring matching. Also checks for partial reflections
        in case the payload is HTML-encoded or modified.
        
        Args:
            response: HTTP response object.
            payload: Payload string to search for.
            
        Returns:
            True if payload (or significant portion) is reflected.
        """
        try:
            content = response.text.lower()
            payload_lower = payload.lower()
            
            # Exact match
            if payload_lower in content:
                return True
            
            # Check if a significant portion of the payload is reflected
            # (handles cases where payload is partially encoded/modified)
            parts = payload_lower.split()
            if len(parts) > 1:
                # Check if most keywords from payload appear in response
                found_count = sum(1 for part in parts if part in content)
                if found_count >= len(parts) * 0.7:  # 70% threshold
                    return True
            
            return False
        except Exception:
            return False
    
    def get_summary(self) -> Dict:
        """Get a summary of scan results."""
        contexts_found: Set[str] = set()
        params_found: Set[str] = set()
        
        for result in self.reflections:
            contexts_found.add(result.context)
            params_found.add(result.parameter)
        
        return {
            "total_reflections": len(self.reflections),
            "contexts_affected": list(contexts_found),
            "parameters_affected": list(params_found),
            "methods_used": set(r.method for r in self.reflections),
        }
