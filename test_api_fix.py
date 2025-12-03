#!/usr/bin/env python3
"""
Test script to verify Azure ML and OpenAI API connectivity
"""
import os
import httpx
import json
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

ML_ENDPOINT = os.getenv("ML_ENDPOINT", "")
ML_API_KEY = os.getenv("ML_API_KEY", "")
OPENAI_ENDPOINT = os.getenv("OPENAI_ENDPOINT", "")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")

print("=" * 70)
print("API CONNECTIVITY TEST")
print("=" * 70)

# Test 1: Check environment variables
print("\n1. Environment Variables Check:")
print(f"   ML_ENDPOINT: {'✓ Set' if ML_ENDPOINT else '✗ Missing'}")
print(f"   ML_API_KEY: {'✓ Set' if ML_API_KEY else '✗ Missing'} (length: {len(ML_API_KEY)})")
print(f"   OPENAI_ENDPOINT: {'✓ Set' if OPENAI_ENDPOINT else '✗ Missing'}")
print(f"   OPENAI_API_KEY: {'✓ Set' if OPENAI_API_KEY else '✗ Missing'} (length: {len(OPENAI_API_KEY)})")

# Test 2: Azure ML Prediction
print("\n2. Testing Azure ML Prediction Endpoint:")
print(f"   URL: {ML_ENDPOINT}")

sample_data = {
    "input_data": {
        "columns": [
            "customer_id", "credit_score", "country", "gender", "age",
            "tenure", "balance", "products_number", "credit_card",
            "active_member", "estimated_salary"
        ],
        "data": [[15634602, 619, "France", "Female", 42, 2, 0.0, 1, 1, 1, 101348.88]]
    }
}

headers = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {ML_API_KEY}"
}

try:
    with httpx.Client(timeout=30.0) as client:
        response = client.post(ML_ENDPOINT, json=sample_data, headers=headers)
        response.raise_for_status()
        result = response.json()
        print(f"   Status: ✓ SUCCESS (HTTP {response.status_code})")
        print(f"   Response: {result}")
except Exception as e:
    print(f"   Status: ✗ FAILED")
    print(f"   Error: {str(e)}")

# Test 3: Azure OpenAI Message Generation
print("\n3. Testing Azure OpenAI Endpoint:")
print(f"   URL: {OPENAI_ENDPOINT}")

openai_payload = {
    "messages": [
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "Say hello in one sentence."}
    ],
    "max_tokens": 50,
    "temperature": 0.7
}

openai_headers = {
    "Content-Type": "application/json",
    "api-key": OPENAI_API_KEY
}

try:
    with httpx.Client(timeout=30.0) as client:
        response = client.post(OPENAI_ENDPOINT, json=openai_payload, headers=openai_headers)
        response.raise_for_status()
        result = response.json()
        message = result["choices"][0]["message"]["content"]
        print(f"   Status: ✓ SUCCESS (HTTP {response.status_code})")
        print(f"   Response: {message}")
except Exception as e:
    print(f"   Status: ✗ FAILED")
    print(f"   Error: {str(e)}")

print("\n" + "=" * 70)
print("TEST COMPLETE")
print("=" * 70)
