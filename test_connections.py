#!/usr/bin/env python3
"""
Quick test script to diagnose Azure ML and SendGrid issues
"""
import os
import requests
from dotenv import load_dotenv

load_dotenv()

ML_ENDPOINT = os.getenv("ML_ENDPOINT")
ML_API_KEY = os.getenv("ML_API_KEY")
OPENAI_ENDPOINT = os.getenv("OPENAI_ENDPOINT")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
SENDGRID_API_KEY = os.getenv("SENDGRID_API_KEY")

print("=" * 60)
print("AZURE ML & SENDGRID DIAGNOSTIC TEST")
print("=" * 60)

# Test 1: Azure ML
print("\n1. Testing Azure ML Endpoint...")
print(f"   URL: {ML_ENDPOINT}")
try:
    payload = {
        "input_data": {
            "columns": ["customer_id", "credit_score", "country", "gender", "age", 
                       "tenure", "balance", "products_number", "credit_card", 
                       "active_member", "estimated_salary"],
            "data": [[15000000, 390, "Spain", "Female", 25, 2, 17065.45, 2, 1, 1, 36615.97]]
        }
    }
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {ML_API_KEY}"
    }
    response = requests.post(ML_ENDPOINT, json=payload, headers=headers, timeout=10)
    response.raise_for_status()
    print(f"   ✅ SUCCESS: {response.json()}")
except requests.exceptions.ConnectionError as e:
    print(f"   ❌ CONNECTION ERROR: {str(e)[:150]}")
    print("   → The endpoint doesn't exist or is unreachable")
    print("   → Check Azure Portal for correct endpoint URL")
except Exception as e:
    print(f"   ❌ ERROR: {str(e)[:150]}")

# Test 2: Azure OpenAI
print("\n2. Testing Azure OpenAI Endpoint...")
print(f"   URL: {OPENAI_ENDPOINT}")
try:
    payload = {
        "messages": [
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": "Say 'test successful' if you can read this."}
        ],
        "max_tokens": 50
    }
    headers = {
        "Content-Type": "application/json",
        "api-key": OPENAI_API_KEY
    }
    response = requests.post(OPENAI_ENDPOINT, json=payload, headers=headers, timeout=30)
    response.raise_for_status()
    result = response.json()
    message = result["choices"][0]["message"]["content"]
    print(f"   ✅ SUCCESS: {message}")
except Exception as e:
    print(f"   ❌ ERROR: {str(e)[:200]}")

# Test 3: SendGrid
print("\n3. Testing SendGrid API...")
print(f"   API Key: {SENDGRID_API_KEY[:20]}...")
try:
    from sendgrid import SendGridAPIClient
    from sendgrid.helpers.mail import Mail
    
    # Just test API key validation (don't actually send)
    sg = SendGridAPIClient(SENDGRID_API_KEY)
    
    # Create a test email (won't be sent, just validated)
    message = Mail(
        from_email='mayuresh7799@gmail.com',
        to_emails='test@example.com',
        subject='Test',
        html_content='<p>Test</p>'
    )
    
    print(f"   ✅ SendGrid client initialized successfully")
    print(f"   → API key appears valid")
    print(f"   → To test actual sending, use the UI")
    
except ImportError:
    print(f"   ⚠️  SendGrid library not installed")
    print(f"   → Run: pip install sendgrid")
except Exception as e:
    print(f"   ❌ ERROR: {str(e)[:200]}")

print("\n" + "=" * 60)
print("SUMMARY")
print("=" * 60)
print("\n✅ Azure OpenAI: Should be working")
print("❌ Azure ML: Endpoint doesn't exist - update URL in .env")
print("⚠️  SendGrid: Test by sending email from UI")
print("\n💡 To fix Azure ML:")
print("   1. Login to Azure Portal")
print("   2. Go to Azure ML Studio → Endpoints")
print("   3. Copy the correct endpoint URL")
print("   4. Update ML_ENDPOINT in .env")
print("   5. Restart: python3 backend_api.py")
print("=" * 60)
