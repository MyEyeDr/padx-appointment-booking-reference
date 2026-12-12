"""Local-only correlation and outcome logging for the PADX reference API.

Never log request bodies, patient identifiers, tokens or sensitive context.
"""
import logging
import re
import time
from uuid import uuid4
from fastapi import FastAPI, Request

logger = logging.getLogger('padx.journey')
if not logger.handlers:
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter('%(levelname)s %(name)s %(message)s'))
    logger.addHandler(handler)
logger.setLevel(logging.INFO)

SAFE_ID = re.compile(r'^[A-Za-z0-9_-]{8,80}$')

def install_journey_observability(app: FastAPI) -> None:
    """Install local correlation middleware once, without logging request payloads."""
    if getattr(app.state, 'padx_observability_installed', False):
        return
    app.state.padx_observability_installed = True

    @app.middleware('http')
    async def correlate(request: Request, call_next):
        """Echo a safe correlation ID and log route-template outcome and duration."""
        candidate = request.headers.get('X-Correlation-ID', '')
        correlation_id = candidate if SAFE_ID.fullmatch(candidate) else str(uuid4())
        started = time.monotonic()
        status = 500
        try:
            response = await call_next(request)
            status = response.status_code
            response.headers['X-Correlation-ID'] = correlation_id
            return response
        finally:
            elapsed_ms = round((time.monotonic() - started) * 1000)
            # Route template avoids logging actual patient, booking or request identifiers.
            route = request.scope.get('route')
            template = getattr(route, 'path', '/unmatched')
            logger.info('correlation_id=%s method=%s route=%s status=%d elapsed_ms=%d',
                        correlation_id, request.method, template, status, elapsed_ms)
