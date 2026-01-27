#!/usr/bin/env python3
"""
Simple launcher for World Engine Backend
Bypasses PowerShell issues for testing
"""

import subprocess
import sys
import time
import requests

def check_server_ready(url: str, timeout: float = 30.0) -> bool:
    """Check if server is ready"""
    start_time: float = time.time()
    while time.time() - start_time < timeout:
        try:
            response: requests.Response = requests.get(url, timeout=5)
            if response.status_code == 200:
                return True
        except requests.RequestException:
            # network-related error or timeout; retry until overall timeout
            pass
        time.sleep(1)
    return False

def main() -> int:
    port = 8010
    host = "127.0.0.1"

    print("🚀 World Engine Backend Launcher (Python)")
    print("==========================================")

    # Try to install dependencies if needed
    try:
        import uvicorn
        print("✅ Dependencies already installed")
    except ImportError:
        print("📦 Installing dependencies...")
        requirements_file = "requirements.txt"

        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", requirements_file])
            print("✅ Dependencies installed")
        except:
            print("❌ Failed to install dependencies")
            return 1

    # Start server
    print(f"🌟 Starting server on {host}:{port}")
    server_process: subprocess.Popen[bytes] = subprocess.Popen([
        sys.executable, "-m", "uvicorn",
        "app.main:app",
        "--host", host,
        "--port", str(port),
        "--reload"
    ])

    try:
        # Wait for server to be ready
        health_url: str = f"http://{host}:{port}/health"
        print("⏳ Waiting for server to start...")

        if check_server_ready(health_url, 30):
            print("🎉 Server ready!")
            print(f"🌐 API: http://{host}:{port}")
            print(f"📚 Docs: http://{host}:{port}/docs")
            print(f"💚 Health: {health_url}")

            # Run smoke test
            print("\n🧪 Running smoke test...")
            result: subprocess.CompletedProcess[bytes] = subprocess.run([sys.executable, "smoke_test.py", str(port)], cwd=".")
            if result.returncode == 0:
                print("✅ Smoke test passed!")
            else:
                print("❌ Smoke test failed!")

            # Keep server running
            print("\n🔄 Server running... Press Ctrl+C to stop")
            server_process.wait()
        else:
            print("❌ Server failed to start within 30 seconds")
            return 1

    except KeyboardInterrupt:
        print("\n🛑 Stopping server...")
    finally:
        server_process.terminate()
        server_process.wait()

    return 0

if __name__ == "__main__":
    sys.exit(main())