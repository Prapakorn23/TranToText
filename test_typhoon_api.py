#!/usr/bin/env python3
"""
Test script for Typhoon Summarizer API
"""

import requests
import json
import time

def test_typhoon_api():
    """Test Typhoon API endpoints"""
    base_url = "http://localhost:8000"
    
    print("Testing Typhoon Summarizer API...")
    print("=" * 50)
    
    # Test 1: Health check
    print("1. Testing health endpoint...")
    try:
        response = requests.get(f"{base_url}/health", timeout=5)
        if response.status_code == 200:
            health_data = response.json()
            print(f"✅ Health check passed")
            print(f"   Model ready: {health_data.get('model_ready', False)}")
            print(f"   Status: {health_data.get('status', 'unknown')}")
        else:
            print(f"❌ Health check failed: HTTP {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Health check failed: {e}")
        return False
    
    # Test 2: Model info
    print("\n2. Testing model info endpoint...")
    try:
        response = requests.get(f"{base_url}/model-info", timeout=10)
        if response.status_code == 200:
            model_info = response.json()
            print(f"✅ Model info retrieved")
            print(f"   Model: {model_info.get('model_name', 'unknown')}")
            print(f"   Device: {model_info.get('device', 'unknown')}")
            print(f"   Ready: {model_info.get('ready', 'unknown')}")
        else:
            print(f"❌ Model info failed: HTTP {response.status_code}")
    except Exception as e:
        print(f"❌ Model info failed: {e}")
    
    # Test 3: Summarization (Thai) with timing
    print("\n3. Testing Thai text summarization with enhanced analysis...")
    thai_text = """
    การเปลี่ยนแปลงสภาพภูมิอากาศเป็นปัญหาสำคัญที่ส่งผลกระทบต่อโลกในปัจจุบัน 
    อุณหภูมิเฉลี่ยของโลกเพิ่มขึ้นอย่างต่อเนื่องเนื่องจากการปล่อยก๊าซเรือนกระจก 
    ผลกระทบที่เห็นได้ชัดเจนคือการละลายของน้ำแข็งขั้วโลก การเพิ่มขึ้นของระดับน้ำทะเล 
    และการเปลี่ยนแปลงรูปแบบสภาพอากาศที่รุนแรงขึ้น การแก้ไขปัญหานี้ต้องอาศัยความร่วมมือ
    จากทุกประเทศในการลดการปล่อยก๊าซเรือนกระจกและพัฒนาพลังงานสะอาด
    """
    
    try:
        payload = {
            "text": thai_text.strip(),
            "max_length": 200,
            "min_length": 80,
            "lang": "th"
        }
        
        start_time = time.time()
        response = requests.post(
            f"{base_url}/summarize",
            json=payload,
            timeout=120  # Longer timeout for enhanced processing
        )
        end_time = time.time()
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Thai summarization successful")
            print(f"   Input length: {result.get('input_length', 0)}")
            print(f"   Output length: {result.get('output_length', 0)}")
            print(f"   Processing time: {result.get('processing_time', 0):.2f} seconds")
            print(f"   Compression ratio: {result.get('compression_ratio', 0):.1f}%")
            print(f"   Summary: {result.get('summary', '')[:150]}...")
        else:
            print(f"❌ Thai summarization failed: HTTP {response.status_code}")
            try:
                error_detail = response.json().get("detail", "")
                print(f"   Error: {error_detail}")
            except:
                pass
    except Exception as e:
        print(f"❌ Thai summarization failed: {e}")
    
    # Test 4: Summarization (English)
    print("\n4. Testing English text summarization...")
    english_text = """
    Artificial Intelligence (AI) has become a transformative technology that is reshaping 
    various industries and aspects of our daily lives. From virtual assistants like Siri 
    and Alexa to autonomous vehicles and medical diagnosis systems, AI is demonstrating 
    remarkable capabilities in processing vast amounts of data and making intelligent decisions. 
    Machine learning algorithms can now recognize patterns, predict outcomes, and even 
    generate human-like text and images. However, the rapid advancement of AI also raises 
    important questions about privacy, job displacement, and ethical considerations.
    """
    
    try:
        payload = {
            "text": english_text.strip(),
            "max_length": 150,
            "min_length": 50,
            "lang": "en"
        }
        
        response = requests.post(
            f"{base_url}/summarize",
            json=payload,
            timeout=60  # Longer timeout for model inference
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ English summarization successful")
            print(f"   Input length: {result.get('input_length', 0)}")
            print(f"   Output length: {result.get('output_length', 0)}")
            print(f"   Summary: {result.get('summary', '')[:100]}...")
        else:
            print(f"❌ English summarization failed: HTTP {response.status_code}")
            try:
                error_detail = response.json().get("detail", "")
                print(f"   Error: {error_detail}")
            except:
                pass
    except Exception as e:
        print(f"❌ English summarization failed: {e}")
    
    print("\n" + "=" * 50)
    print("Typhoon API testing completed!")
    return True

if __name__ == "__main__":
    test_typhoon_api()
