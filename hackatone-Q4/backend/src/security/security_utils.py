"""
Security utilities and middleware for the Physical AI & Humanoid Robotics book application
Provides input validation, rate limiting, and other security measures
"""
from fastapi import Request, HTTPException, status
from fastapi.responses import JSONResponse
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
import re
from typing import Optional
import bleach
from urllib.parse import urlparse


# Initialize rate limiter
limiter = Limiter(key_func=get_remote_address)


def validate_input(input_text: str, max_length: int = 10000) -> str:
    """
    Validate and sanitize user input to prevent injection attacks
    """
    if not isinstance(input_text, str):
        raise ValueError("Input must be a string")
    
    if len(input_text) > max_length:
        raise ValueError(f"Input exceeds maximum length of {max_length} characters")
    
    # Sanitize the input to remove potentially dangerous HTML
    # Only allow safe HTML tags if needed
    sanitized_input = bleach.clean(input_text, strip=True)
    
    return sanitized_input


def validate_email(email: str) -> bool:
    """
    Validate email format using regex
    """
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


def validate_url(url: str) -> bool:
    """
    Validate URL format
    """
    try:
        result = urlparse(url)
        return all([result.scheme, result.netloc])
    except Exception:
        return False


def is_safe_content(content: str) -> tuple[bool, str]:
    """
    Check if content is safe from XSS and other injection attacks
    Returns (is_safe, reason_if_unsafe)
    """
    # Check for potential XSS attempts
    dangerous_patterns = [
        r'<script[^>]*>.*?</script>',  # JavaScript tags
        r'javascript:',               # JavaScript protocol
        r'on\w+\s*=',                 # Event handlers (onclick, onload, etc.)
        r'<iframe[^>]*>.*?</iframe>', # iframe tags
        r'<object[^>]*>.*?</object>', # object tags
        r'<embed[^>]*>.*?</embed>'    # embed tags
    ]
    
    for pattern in dangerous_patterns:
        if re.search(pattern, content, re.IGNORECASE):
            return False, f"Potentially dangerous content detected: {pattern}"
    
    return True, "Content is safe"


def sanitize_content(content: str) -> str:
    """
    Sanitize content to remove potentially harmful elements
    """
    # First validate if content is safe
    is_safe, reason = is_safe_content(content)
    if not is_safe:
        raise ValueError(f"Unsafe content: {reason}")
    
    # Use bleach to sanitize content, allowing only safe HTML tags
    # For educational content, we might allow more tags than typically recommended
    allowed_tags = [
        'p', 'br', 'strong', 'em', 'u', 'ol', 'ul', 'li', 
        'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 
        'pre', 'code', 'blockquote', 'a', 'img',
        'table', 'thead', 'tbody', 'tr', 'td', 'th'
    ]
    
    allowed_attributes = {
        'a': ['href', 'title', 'rel'],
        'img': ['src', 'alt', 'title', 'width', 'height'],
        'code': ['class']
    }
    
    cleaned_content = bleach.clean(
        content, 
        tags=allowed_tags, 
        attributes=allowed_attributes,
        strip=True
    )
    
    return cleaned_content


def setup_security(app):
    """
    Setup security measures for the FastAPI application
    """
    # Add rate limiting
    app.state.limiter = limiter
    app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
    
    # Add security headers middleware
    @app.middleware("http")
    async def add_security_headers(request: Request, call_next):
        response = await call_next(request)
        # Add common security headers
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        return response
    
    # Add input validation middleware
    @app.middleware("http")
    async def input_validation_middleware(request: Request, call_next):
        # For POST requests, validate content length and type if needed
        if request.method in ["POST", "PUT", "PATCH"]:
            try:
                body_bytes = await request.body()
                if body_bytes:
                    body_str = body_bytes.decode('utf-8')
                    # Simple check to ensure body isn't excessively large
                    # In a real implementation, we'd use more nuanced checks
                    if len(body_str) > 10 * 1024 * 1024:  # 10MB max
                        return JSONResponse(
                            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                            content={"detail": "Request body too large"}
                        )
            except UnicodeDecodeError:
                # If we can't decode the body, let the normal error handling take place
                pass
        
        response = await call_next(request)
        return response


# Common security exceptions
class SecurityValidationError(Exception):
    """Raised when input fails security validation"""
    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)


class RateLimitError(Exception):
    """Raised when rate limit is exceeded"""
    def __init__(self, message: str = "Rate limit exceeded"):
        self.message = message
        super().__init__(self.message)