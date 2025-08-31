import prometheus_client
from prometheus_client import Counter, Gauge, Histogram, Summary
import threading

# Global dictionary to hold all metrics
_metrics = {}
# Lock for thread-safe initialization
_lock = threading.Lock()
# Flag to track initialization status
_initialized = False

def _create_metrics():
    """Initialize and register Prometheus metrics."""
    global _metrics
    
    # HTTP request metrics
    _metrics['http_requests_total'] = Counter(
        'http_requests_total',
        'Total number of HTTP requests',
        ['method', 'endpoint', 'status_code']
    )
    
    _metrics['http_errors_total'] = Counter(
        'http_errors_total',
        'Total number of HTTP errors',
        ['method', 'endpoint', 'status_code', 'error_type']
    )
    
    _metrics['http_request_duration_seconds'] = Histogram(
        'http_request_duration_seconds',
        'HTTP request duration in seconds',
        ['method', 'endpoint'],
        buckets=(0.01, 0.05, 0.1, 0.5, 1, 5, 10)
    )
    
    _metrics['http_requests_in_progress'] = Gauge(
        'http_requests_in_progress',
        'Current number of HTTP requests in progress',
        ['method', 'endpoint']
    )
    
    # Custom application metrics
    _metrics['custom_events_total'] = Counter(
        'custom_events_total',
        'Total number of custom application events',
        ['event_type']
    )
    
    _metrics['resource_usage'] = Summary(
        'resource_usage',
        'Resource usage statistics',
        ['resource_type', 'unit']
    )

def start_metrics_server(port=8000):
    """Start Prometheus metrics HTTP server.
    
    Args:
        port: Port number to expose metrics (default: 8000)
    """
    global _initialized
    with _lock:
        if not _initialized:
            _create_metrics()
            prometheus_client.start_http_server(port)
            _initialized = True

def get_metrics():
    """Get the metrics dictionary.
    
    Returns:
        Dictionary containing all initialized metrics.
    """
    global _initialized
    if not _initialized:
        with _lock:
            if not _initialized:
                _create_metrics()
                _initialized = True
    return _metrics