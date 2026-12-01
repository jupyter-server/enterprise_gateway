"""Tornado web app for enterprise_gateway."""

# Copyright (c) Jupyter Development Team.
# Distributed under the terms of the Modified BSD License.

from jupyter_server.prometheus.log_functions import prometheus_log_method
from tornado import web
from tornado.web import RequestHandler


class EnterpriseGatewayWebApp(web.Application):
    """
    Custom Tornado web application that handles all HTTP traffic for the Enterprise Gateway.
    """

    def log_request(self, handler: RequestHandler) -> None:
        """Log the request as Tornado does, then record it in jupyter_server's request histogram."""
        super().log_request(handler)
        prometheus_log_method(handler)
