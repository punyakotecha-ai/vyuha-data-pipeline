import time
import logging
from enum import Enum
from typing import Optional, Dict, Any
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

logger = logging.getLogger(__name__)


class CircuitState(Enum):
    """Circuit breaker states."""
    CLOSED = "closed"
    OPEN = "open"
    HALF_OPEN = "half_open"


class CircuitBreaker:
    """
    Circuit breaker pattern implementation for handling API rate limits and failures.
    
    States:
    - CLOSED: Normal operation, requests pass through
    - OPEN: Failures detected, requests blocked
    - HALF_OPEN: Testing if service recovered
    """
    
    def __init__(
        self,
        failure_threshold: int = 5,
        recovery_timeout: int = 60,
        expected_exception: tuple = (requests.RequestException,)
    ):
        """
        Initialize Circuit Breaker.
        
        Args:
            failure_threshold: Number of failures before opening circuit
            recovery_timeout: Seconds before attempting recovery
            expected_exception: Exceptions that trigger circuit breaker
        """
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.expected_exception = expected_exception
        
        self.failure_count = 0
        self.state = CircuitState.CLOSED
        self.last_failure_time = None
        self.success_count = 0

    def call(self, func, *args, **kwargs) -> Any:
        """
        Execute function with circuit breaker protection.
        
        Args:
            func: Function to execute
            *args: Function arguments
            **kwargs: Function keyword arguments
            
        Returns:
            Function result
            
        Raises:
            Exception: If circuit is OPEN or function fails
        """
        if self.state == CircuitState.OPEN:
            if self._should_attempt_reset():
                self.state = CircuitState.HALF_OPEN
                logger.info("Circuit breaker entering HALF_OPEN state")
            else:
                raise Exception(
                    f"Circuit breaker is OPEN. Retry after "
                    f"{self.recovery_timeout - (time.time() - self.last_failure_time):.0f}s"
                )
        
        try:
            result = func(*args, **kwargs)
            self._on_success()
            return result
        except self.expected_exception as e:
            self._on_failure()
            raise

    def _on_success(self):
        """Handle successful call."""
        self.failure_count = 0
        
        if self.state == CircuitState.HALF_OPEN:
            self.success_count += 1
            if self.success_count >= 2:
                self.state = CircuitState.CLOSED
                self.success_count = 0
                logger.info("Circuit breaker CLOSED - service recovered")

    def _on_failure(self):
        """Handle failed call."""
        self.failure_count += 1
        self.last_failure_time = time.time()
        self.success_count = 0
        
        if self.failure_count >= self.failure_threshold:
            self.state = CircuitState.OPEN
            logger.warning(
                f"Circuit breaker OPEN after {self.failure_count} failures"
            )

    def _should_attempt_reset(self) -> bool:
        """Check if enough time passed to attempt recovery."""
        if self.last_failure_time is None:
            return False
        return (time.time() - self.last_failure_time) >= self.recovery_timeout


class APIConnector:
    """API connector with Circuit Breaker pattern for rate limit handling."""
    
    def __init__(
        self,
        base_url: str,
        timeout: int = 10,
        max_retries: int = 3,
        backoff_factor: float = 0.3
    ):
        """
        Initialize API connector.
        
        Args:
            base_url: Base URL for API
            timeout: Request timeout in seconds
            max_retries: Maximum retry attempts
            backoff_factor: Backoff factor for retries
        """
        self.base_url = base_url
        self.timeout = timeout
        
        # Setup session with retry strategy
        self.session = self._create_session(max_retries, backoff_factor)
        
        # Circuit breaker for rate limit handling
        self.circuit_breaker = CircuitBreaker(
            failure_threshold=5,
            recovery_timeout=60,
            expected_exception=(
                requests.RequestException,
                requests.Timeout,
                requests.ConnectionError
            )
        )

    def _create_session(self, max_retries: int, backoff_factor: float) -> requests.Session:
        """
        Create session with retry strategy.
        
        Args:
            max_retries: Maximum retry attempts
            backoff_factor: Backoff factor
            
        Returns:
            Configured requests Session
        """
        session = requests.Session()
        
        retry_strategy = Retry(
            total=max_retries,
            status_forcelist=[429, 500, 502, 503, 504],  # Rate limit & server errors
            allowed_methods=frozenset(["HEAD", "GET", "OPTIONS"]),
            backoff_factor=backoff_factor
        )
        
        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("http://", adapter)
        session.mount("https://", adapter)
        
        return session

    def fetch_data(
        self,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, str]] = None
    ) -> Dict[str, Any]:
        """
        Fetch data from API with circuit breaker protection.
        
        Args:
            endpoint: API endpoint (relative to base_url)
            params: Query parameters
            headers: Request headers
            
        Returns:
            JSON response data
            
        Raises:
            Exception: If circuit is OPEN or request fails
        """
        url = f"{self.base_url}/{endpoint}".rstrip('/')
        
        def _request():
            response = self.session.get(
                url,
                params=params,
                headers=headers,
                timeout=self.timeout
            )
            response.raise_for_status()
            return response.json()
        
        # Execute with circuit breaker protection
        return self.circuit_breaker.call(_request)

    def post_data(
        self,
        endpoint: str,
        data: Optional[Dict[str, Any]] = None,
        json: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, str]] = None
    ) -> Dict[str, Any]:
        """
        POST data to API with circuit breaker protection.
        
        Args:
            endpoint: API endpoint
            data: Form data
            json: JSON body data
            headers: Request headers
            
        Returns:
            JSON response data
        """
        url = f"{self.base_url}/{endpoint}".rstrip('/')
        
        def _request():
            response = self.session.post(
                url,
                data=data,
                json=json,
                headers=headers,
                timeout=self.timeout
            )
            response.raise_for_status()
            return response.json()
        
        return self.circuit_breaker.call(_request)

    def get_circuit_state(self) -> str:
        """
        Get current circuit breaker state.
        
        Returns:
            Circuit state name
        """
        return self.circuit_breaker.state.value