import os
import pytest
import requests
from dotenv import load_dotenv

load_dotenv()

DEFAULT_BASE_URL = "http://localhost:8501"


@pytest.fixture(scope="session")
def base_url(pytestconfig) -> str:
    cli_url = pytestconfig.getoption("base_url")
    if cli_url:
        return cli_url
    env_url = os.getenv("PLAYWRIGHT_BASE_URL")
    if env_url:
        return env_url
    return DEFAULT_BASE_URL


@pytest.fixture(scope="session")
def ensure_ui_alive(pytestconfig, base_url: str):
    run_flag = pytestconfig.getoption("base_url") or os.getenv("RUN_PLAYWRIGHT") or os.getenv("PLAYWRIGHT_BASE_URL")
    if not run_flag:
        pytest.skip("Playwright UI tests disabled (set RUN_PLAYWRIGHT=1 or provide --base-url/PLAYWRIGHT_BASE_URL)")
    try:
        resp = requests.get(base_url, timeout=2)
        if resp.status_code >= 400:
            pytest.skip(f"UI not ready at {base_url} (status {resp.status_code})")
    except Exception:
        pytest.skip(f"UI not reachable at {base_url}")
    return True
