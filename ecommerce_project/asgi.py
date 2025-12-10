# ASGI setup for our ecommerce project
# This is what allows Django to handle asynchronous requests

import os
from django.core.asgi import get_asgi_application

# Tell Django which settings to use
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecommerce_project.settings')

# This is the ASGI app Django uses
application = get_asgi_application()
