import time
import logging

logger = logging.getLogger(__name__)

class RequestLoggingMiddleware:
    """
    Middleware to log the details of every incoming request.
    Logs include the HTTP method, requested path, response status code, and the total processing time.
    """
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        """
        Intercepts the incoming request, measures processing time, and logs the result.
        """
        start_time = time.time()
        response = self.get_response(request)
        duration = time.time() - start_time
        logger.info(
            f"{request.method} {request.path} - {response.status_code} - {duration:.2f}s"
        )
        return response

# Register it in settings.py MIDDLEWARE list as:
# 'events.middleware.RequestLoggingMiddleware',
