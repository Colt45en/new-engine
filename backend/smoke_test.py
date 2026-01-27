#!/usr/bin/env python3
"""
Simple smoke test for World Engine Backend
Python version to bypass PowerShell issues
"""

import sys
from typing import Any, Literal
import requests

def test_server_health(base_url: str) -> bool:
    """Test server health endpoint"""
    print("1️⃣  Testing server health...")
    try:
        response: requests.Response = requests.get(f"{base_url}/health", timeout=10)
        if response.status_code == 200:
            print("✅ Server is healthy")
            return True
        else:
            print(f"❌ Server health check failed: {response.status_code}")
            return False
    except requests.exceptions.RequestException as e: requests.RequestException:
        print(f"❌ Cannot connect to server at {base_url}: {e}")
        print("💡 Make sure the server is running")
        return False

def test_world_creation(base_url: str) -> tuple[Literal[False], None] | tuple[Literal[True], Any]:
    """Test world creation"""
    print("2️⃣  Testing world creation...")
    world_data: dict[str, str] = {
        "name": "SmokeTest World",
        "description": "Automated smoke test world",
        "center_chunk": "C_0_0"
    }

    try:
        response: requests.Response = requests.post(
            f"{base_url}/api/worlds/",
            json=world_data,
            timeout=30
        )

        if response.status_code in (200, 201):
            world = response.json()
            print("✅ World created successfully")

            # Validate required fields
            required_fields: list[str] = ["id", "name", "biome", "chunks", "metrics", "bundle"]
            missing_fields: list[str] = [f for f: str in required_fields if f not in world]

            if missing_fields:
                print(f"❌ Missing required fields: {missing_fields}")
                return False, None
            else:
                print("✅ All required fields present")
                return True, world["id"]
        else:
            print(f"❌ World creation failed: {response.status_code}")
            print(f"Response: {response.text}")
            return False, None
    except requests.exceptions.RequestException as e: requests.RequestException:
        print(f"❌ World creation error: {e}")
        return False, None

def test_world_retrieval(base_url: str, world_id: str) -> bool:
    """Test world retrieval"""
    print("3️⃣  Testing world retrieval...")
    try:
        response: requests.Response = requests.get(f"{base_url}/api/worlds/{world_id}", timeout=10)

        if response.status_code == 200:
            world = response.json()
            print("✅ World retrieved successfully")

            # Validate structure
            if "bundle" in world and isinstance(world["bundle"], dict):
                print("✅ Bundle data present")
                return True
            else:
                print("❌ Bundle data missing or invalid")
                return False
        else:
            print(f"❌ World retrieval failed: {response.status_code}")
            return False
    except requests.exceptions.RequestException as e: requests.RequestException:
        print(f"❌ World retrieval error: {e}")
        return False

def test_world_listing(base_url: str) -> bool:
    """Test world listing"""
    print("4️⃣  Testing world listing...")
    try:
        response: requests.Response = requests.get(f"{base_url}/api/worlds/", timeout=10)

        if response.status_code == 200:
            worlds = response.json()
            print(f"✅ World listing successful (found {len(worlds)} worlds)")
            return True
        else:
            print(f"❌ World listing failed: {response.status_code}")
            return False
    except requests.exceptions.RequestException as e: requests.RequestException:
        print(f"❌ World listing error: {e}")
        return False

def main() -> int:
    if len(sys.argv) > 1:
        port = int(sys.argv[1])
    else:
        port = 8010

    host = "127.0.0.1"
    base_url: str = f"http://{host}:{port}"

    print("🧪 World Engine Smoke Test (Python)")
    print("====================================")

    # Run tests
    tests_passed = 0
    total_tests = 4

    # Test 1: Health
    if test_server_health(base_url):
        tests_passed += 1
    print()

    # Test 2: World creation
    success, world_id = test_world_creation(base_url)
    if success:
        tests_passed += 1
    print()

    # Test 3: World retrieval (only if creation succeeded)
    if success and world_id:
        if test_world_retrieval(base_url, world_id):
            tests_passed += 1
        print()

    # Test 4: World listing
    if test_world_listing(base_url):
        tests_passed += 1
    print()

    # Summary
    print("📊 Test Results:")
    print(f"   Passed: {tests_passed}/{total_tests}")

    if tests_passed == total_tests:
        print("🎉 All tests passed!")
        return 0
    else:
        print("❌ Some tests failed")
        return 1

if __name__ == "__main__":
    sys.exit(main())
