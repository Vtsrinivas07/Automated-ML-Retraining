#!/usr/bin/env python3
"""
Test script for the Automated ML Model Retraining Service.
This script demonstrates the complete workflow.
"""
import requests
import time
import json

BASE_URL = "http://localhost:8000"

def print_section(title):
    """Print a formatted section header"""
    print("\n" + "="*60)
    print(f"  {title}")
    print("="*60 + "\n")

def test_health_check():
    """Test service health"""
    print_section("1. Health Check")
    
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    response = requests.get(f"{BASE_URL}/api/model/health")
    print(f"\nModel Health Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")

def test_model_info():
    """Get current model information"""
    print_section("2. Current Model Information")
    
    response = requests.get(f"{BASE_URL}/api/model/info")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")

def test_submit_metrics(accuracy):
    """Submit performance metrics"""
    print_section(f"3. Submit Metrics (Accuracy: {accuracy})")
    
    payload = {"accuracy": accuracy}
    response = requests.post(
        f"{BASE_URL}/api/metrics",
        json=payload
    )
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")

def test_trigger_retraining():
    """Trigger retraining by submitting low accuracy"""
    print_section("4. Trigger Retraining (Low Accuracy)")
    
    # Submit low accuracy to trigger retraining
    payload = {"accuracy": 0.70}
    response = requests.post(
        f"{BASE_URL}/api/metrics",
        json=payload
    )
    print(f"Submitted low accuracy: {payload['accuracy']}")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    print("\nWaiting for retraining to complete (30 seconds)...")
    for i in range(6):
        time.sleep(5)
        print(f"  {(i+1)*5}s elapsed...")
    
    # Check updated model info
    print("\nChecking updated model information:")
    response = requests.get(f"{BASE_URL}/api/model/info")
    print(f"Response: {json.dumps(response.json(), indent=2)}")

def main():
    """Run all tests"""
    print("\n" + "🤖 " + "="*56)
    print("  Automated ML Model Retraining Service - Test Suite")
    print("="*60)
    
    try:
        # Test 1: Health checks
        test_health_check()
        time.sleep(2)
        
        # Test 2: Get model info
        test_model_info()
        time.sleep(2)
        
        # Test 3: Submit good metrics
        test_submit_metrics(0.92)
        time.sleep(2)
        
        # Test 4: Trigger retraining
        test_trigger_retraining()
        
        print_section("✅ All Tests Completed")
        print("Check the logs for detailed task execution:")
        print("  docker logs ml-worker -f")
        print("  docker logs ml-beat -f")
        
    except requests.exceptions.ConnectionError:
        print("\n❌ ERROR: Cannot connect to the service.")
        print("Make sure the service is running:")
        print("  docker-compose up")
    except Exception as e:
        print(f"\n❌ ERROR: {e}")

if __name__ == "__main__":
    main()
