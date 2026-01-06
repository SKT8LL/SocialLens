import subprocess
import time
import sys
import requests
import pytest


def _docker_available() -> bool:
    try:
        subprocess.run(["docker", "info"], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=5)
        return True
    except Exception:
        return False


if not _docker_available():
    pytest.skip("Docker daemon not available", allow_module_level=True)


def run_command(cmd, shell=False):

    print(f"Running: {cmd}")
    result = subprocess.run(cmd, shell=shell, text=True, capture_output=True)
    if result.returncode != 0:
        print(f"Error executing command: {cmd}")
        print(result.stderr)
        return False
    return True

def test_docker_e2e():
    print("=== Starting Docker E2E Test ===")
    
    # 1. Build
    print("[1/4] Building Docker Image...")
    if not run_command(["docker", "build", "-t", "social-lens-test", "."]):
        sys.exit(1)

    # 2. Run
    print("[2/4] Running Container (Mock Mode)...")
    # Run detached, map port 8502 (to avoid conflict with running 8501 app if any), set MOCK_MODE
    container_name = "social-lens-e2e-container"
    # Remove if exists
    subprocess.run(["docker", "rm", "-f", container_name], capture_output=True)
    
    run_cmd = [
        "docker", "run", "-d", 
        "--name", container_name,
        "-p", "8502:8501",
        "-e", "MOCK_MODE=true",
        "social-lens-test"
    ]
    if not run_command(run_cmd):
        sys.exit(1)

    try:
        # 3. Health Check / Availability
        print("[3/4] Waiting for service to start...")
        success = False
        for i in range(15):
            time.sleep(2)
            try:
                resp = requests.get("http://localhost:8502/_stcore/health", timeout=2)
                if resp.status_code == 200:
                    print("Health check passed!")
                    success = True
                    break
                else:
                    print(f"Health check status: {resp.status_code}")
            except Exception as e:
                print(f"Waiting... ({e})")
        
        if not success:
            print("Failed to connect to Docker container.")
            # Print logs
            logs = subprocess.run(["docker", "logs", container_name], capture_output=True, text=True)
            print("Container Logs:")
            print(logs.stdout)
            print(logs.stderr)
            sys.exit(1)
            
        print("[4/4] Running Playwright E2E Tests...")
        # Run playwright tests against the docker container
        pw_result = subprocess.run(
            ["uv", "run", "pytest", "tests/test_playwright_e2e.py", "--base-url", "http://localhost:8502"],
            text=True, capture_output=True
        )
        print(pw_result.stdout)
        if pw_result.returncode != 0:
            print("Playwright tests failed!")
            print(pw_result.stderr)
            sys.exit(1)

        print("Verification Successful!")
        
    finally:
        # 4. Cleanup
        print("Cleaning up...")
        subprocess.run(["docker", "rm", "-f", container_name], capture_output=True)
        print("=== Docker E2E Test Finished ===")

if __name__ == "__main__":
    test_docker_e2e()
