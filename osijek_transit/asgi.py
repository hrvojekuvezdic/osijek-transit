"""
ASGI config for osijek_transit project.

It exposes the ASGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/6.0/howto/deployment/asgi/
"""

import os

from django.core.asgi import get_asgi_application
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack
import delays.routing
import transit.routing
import complaints.routing

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'osijek_transit.settings')

application = ProtocolTypeRouter({
    'http': get_asgi_application(),
    'websocket': AuthMiddlewareStack(
        URLRouter(
            delays.routing.websocket_urlpatterns +
            transit.routing.websocket_urlpatterns +
            complaints.routing.websocket_urlpatterns
        )
    ),
})
