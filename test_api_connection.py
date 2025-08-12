#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test ComicMotion API Connection
"""

import requests
import json

def test_comic_motion_api():
    """Test if ComicMotion API is working"""
    
    print("🧪 Testing ComicMotion API Connection")
    print("=" * 50)
    
    api_url = 'http://localhost:8080/invocations'
    
    # Test 1: Simple status check
    print("1. Testing API connectivity...")
    try:
        response = requests.get('http://localhost:8080', timeout=5)
        print(f"   ✅ Server is responding on port 8080")
    except requests.exceptions.ConnectionError:
        print(f"   ❌ Cannot connect to localhost:8080")
        print(f"   💡 Make sure ComicMotion agent is running:")
        print(f"      python comic_motion_strands_agent.py")
        return False
    except Exception as e:
        print(f"   ⚠️ Connection test failed: {e}")
    
    # Test 2: API endpoint test
    print("\n2. Testing API endpoint...")
    try:
        test_payload = {
            "prompt": "What's the status of my projects?"
        }
        
        response = requests.post(api_url, 
                               json=test_payload,
                               headers={'Content-Type': 'application/json'},
                               timeout=30)
        
        print(f"   Status Code: {response.status_code}")
        
        if response.ok:
            result = response.json()
            print(f"   ✅ API is working!")
            print(f"   Response: {result}")
            return True
        else:
            print(f"   ❌ API returned error: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
            
    except requests.exceptions.Timeout:
        print(f"   ❌ API request timed out")
        return False
    except requests.exceptions.ConnectionError:
        print(f"   ❌ Cannot connect to API endpoint")
        return False
    except Exception as e:
        print(f"   ❌ API test failed: {e}")
        return False

def test_file_conversion():
    """Test actual file conversion"""
    
    print("\n3. Testing file conversion...")
    
    # Check if chapter1.pdf exists
    import os
    if not os.path.exists('input/chapter1.pdf'):
        print("   ⚠️ chapter1.pdf not found in input/ directory")
        print("   💡 Please ensure the PDF file is in the input/ directory")
        return False
    
    api_url = 'http://localhost:8080/invocations'
    
    try:
        test_payload = {
            "prompt": "Convert input/chapter1.pdf to a mobile video"
        }
        
        print(f"   Sending request: {test_payload['prompt']}")
        
        response = requests.post(api_url, 
                               json=test_payload,
                               headers={'Content-Type': 'application/json'},
                               timeout=60)  # Longer timeout for conversion
        
        print(f"   Status Code: {response.status_code}")
        
        if response.ok:
            result = response.json()
            print(f"   ✅ Conversion request accepted!")
            print(f"   Response: {result}")
            return True
        else:
            print(f"   ❌ Conversion failed: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"   ❌ Conversion test failed: {e}")
        return False

def main():
    """Main test function"""
    
    # Test API connection
    api_working = test_comic_motion_api()
    
    if api_working:
        # Test file conversion
        conversion_working = test_file_conversion()
        
        if conversion_working:
            print(f"\n🎉 All tests passed! ComicMotion API is working correctly.")
            print(f"💡 You can now use the Web UI at http://localhost:5000")
        else:
            print(f"\n⚠️ API is working but conversion failed.")
            print(f"   Check if the PDF file exists and is valid.")
    else:
        print(f"\n❌ ComicMotion API is not working.")
        print(f"💡 Troubleshooting steps:")
        print(f"   1. Make sure ComicMotion agent is running:")
        print(f"      python comic_motion_strands_agent.py")
        print(f"   2. Check if port 8080 is available")
        print(f"   3. Check AWS credentials are configured")

if __name__ == "__main__":
    main()