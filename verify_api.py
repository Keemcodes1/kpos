import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'kpos_project.settings')
django.setup()

from rest_framework.test import APIClient

def check_endpoints():
    client = APIClient()
    endpoints = [
        '/api/users/',
        '/api/products/',
        '/api/sales/',
        '/api/invoices/',
    ]
    
    print("Checking API Endpoints...")
    for endpoint in endpoints:
        response = client.get(endpoint)
        print(f"{endpoint}: {response.status_code}")

if __name__ == '__main__':
    check_endpoints()
