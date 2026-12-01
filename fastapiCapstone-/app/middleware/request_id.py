import re
import time
import uuid
from typing import Callable

import structlog
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware


logger = structlog.get_logger()


class RequestIDMiddleware(BaseHTTPMiddleware):
	"""Middleware for request ID tracking and request duration measurement."""
	
	async def dispatch(self, request: Request, call_next: Callable) -> Response:
		# Clear contextvars at beginning of request
		structlog.contextvars.clear_contextvars()
		
		# Extract or generate request ID
		request_id = request.headers.get("X-Request-ID", "")
		if request_id and self._is_valid_request_id(request_id):
			pass  # Use the provided request_id
		else:
			# Generate UUID if not provided or invalid
			request_id = uuid.uuid4().hex
		
		# Bind request_id to contextvars for all subsequent logging in this request
		structlog.contextvars.bind_contextvars(request_id=request_id)
		
		# Measure request duration
		start_time = time.perf_counter()
		
		try:
			# Call the next middleware/route
			response = await call_next(request)
		finally:
			# Calculate duration and emit request_completed event
			end_time = time.perf_counter()
			duration_ms = (end_time - start_time) * 1000
			
			# Get path without query string
			path = request.url.path
			
			# Try to get path template from matched route
			path_template = None
			if request.scope.get("route"):
				path_template = request.scope["route"].path
			
			logger.info(
				"request_completed",
				request_id=request_id,
				method=request.method,
				path=path,
				path_template=path_template,
				status_code=response.status_code,
				duration_ms=round(duration_ms, 2),
			)
			
			# Add X-Request-ID to response header
			response.headers["X-Request-ID"] = request_id
			
			# Clear contextvars after request
			structlog.contextvars.clear_contextvars()
		
		return response
	
	@staticmethod
	def _is_valid_request_id(request_id: str) -> bool:
		"""Validate request ID: 1-64 chars, alphanumeric/underscore/hyphen only."""
		if not request_id or len(request_id) > 64 or len(request_id) < 1:
			return False
		# Allow letters, numbers, underscore, hyphen
		return bool(re.match(r"^[a-zA-Z0-9_-]+$", request_id))
