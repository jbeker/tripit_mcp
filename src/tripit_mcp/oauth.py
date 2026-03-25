import json
import os
import stat
import webbrowser
from pathlib import Path
from urllib.parse import parse_qs

from authlib.integrations.httpx_client import OAuth1Client
from dotenv import load_dotenv

CREDENTIALS_PATH = Path.home() / ".tripit_mcp" / "credentials.json"


def load_credentials() -> dict:
    load_dotenv()

    # Option 1: Basic auth (username/password)
    username = os.environ.get("TRIPIT_USERNAME")
    password = os.environ.get("TRIPIT_PASSWORD")
    if username and password:
        return {
            "auth_type": "basic",
            "username": username,
            "password": password,
        }

    # Option 2: OAuth from env vars
    consumer_key = os.environ.get("TRIPIT_CONSUMER_KEY")
    consumer_secret = os.environ.get("TRIPIT_CONSUMER_SECRET")
    access_token = os.environ.get("TRIPIT_ACCESS_TOKEN")
    access_token_secret = os.environ.get("TRIPIT_ACCESS_TOKEN_SECRET")

    if all([consumer_key, consumer_secret, access_token, access_token_secret]):
        return {
            "auth_type": "oauth",
            "consumer_key": consumer_key,
            "consumer_secret": consumer_secret,
            "access_token": access_token,
            "access_token_secret": access_token_secret,
        }

    # Option 3: Saved credentials file
    if CREDENTIALS_PATH.exists():
        with open(CREDENTIALS_PATH) as f:
            creds = json.load(f)
            if "auth_type" not in creds:
                creds["auth_type"] = "oauth"
            return creds

    raise RuntimeError(
        "No TripIt credentials found. Either:\n"
        "  1. Set TRIPIT_USERNAME and TRIPIT_PASSWORD for basic auth, or\n"
        "  2. Set TRIPIT_CONSUMER_KEY, TRIPIT_CONSUMER_SECRET, "
        "TRIPIT_ACCESS_TOKEN, TRIPIT_ACCESS_TOKEN_SECRET for OAuth, or\n"
        "  3. Run 'tripit-mcp setup' for interactive setup."
    )


def run_oauth_setup():
    load_dotenv()
    print("TripIt MCP Setup\n")
    print("Choose authentication method:")
    print("  1. Basic auth (TripIt username/password)")
    print("  2. OAuth 1.0a (requires API consumer key/secret)")
    choice = input("\nEnter 1 or 2: ").strip()

    if choice == "1":
        _setup_basic_auth()
    elif choice == "2":
        _setup_oauth()
    else:
        print("Invalid choice.")


def _setup_basic_auth():
    username = input("Enter TripIt email: ").strip()
    password = input("Enter TripIt password: ").strip()

    credentials = {
        "auth_type": "basic",
        "username": username,
        "password": password,
    }

    CREDENTIALS_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(CREDENTIALS_PATH, "w") as f:
        json.dump(credentials, f, indent=2)
    os.chmod(CREDENTIALS_PATH, stat.S_IRUSR | stat.S_IWUSR)

    print(f"\nCredentials saved to {CREDENTIALS_PATH}")
    print("You can now run: tripit-mcp serve")


def _setup_oauth():
    consumer_key = os.environ.get("TRIPIT_CONSUMER_KEY") or input("Enter TripIt Consumer Key: ").strip()
    consumer_secret = os.environ.get("TRIPIT_CONSUMER_SECRET") or input("Enter TripIt Consumer Secret: ").strip()

    # Step 1: Get request token
    client = OAuth1Client(
        client_id=consumer_key,
        client_secret=consumer_secret,
    )
    resp = client.post("https://api.tripit.com/oauth/request_token")
    if resp.status_code != 200:
        raise RuntimeError(f"Failed to get request token: HTTP {resp.status_code} - {resp.text}")
    token_data = parse_qs(resp.text)
    request_token = {
        "oauth_token": token_data["oauth_token"][0],
        "oauth_token_secret": token_data["oauth_token_secret"][0],
    }

    # Step 2: Authorize
    authorize_url = (
        f"https://www.tripit.com/oauth/authorize"
        f"?oauth_token={request_token['oauth_token']}"
        f"&oauth_callback=oob"
    )
    print(f"\nOpening browser for authorization...\n{authorize_url}")
    webbrowser.open(authorize_url)
    input("\nPress Enter after you have authorized the app in your browser...")

    # Step 3: Exchange for access token
    client = OAuth1Client(
        client_id=consumer_key,
        client_secret=consumer_secret,
        token=request_token["oauth_token"],
        token_secret=request_token["oauth_token_secret"],
    )
    resp = client.post("https://api.tripit.com/oauth/access_token")
    if resp.status_code != 200:
        raise RuntimeError(f"Failed to get access token: HTTP {resp.status_code} - {resp.text}")
    token_data = parse_qs(resp.text)

    # Step 4: Save credentials
    credentials = {
        "auth_type": "oauth",
        "consumer_key": consumer_key,
        "consumer_secret": consumer_secret,
        "access_token": token_data["oauth_token"][0],
        "access_token_secret": token_data["oauth_token_secret"][0],
    }

    CREDENTIALS_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(CREDENTIALS_PATH, "w") as f:
        json.dump(credentials, f, indent=2)
    os.chmod(CREDENTIALS_PATH, stat.S_IRUSR | stat.S_IWUSR)

    print(f"\nCredentials saved to {CREDENTIALS_PATH}")
    print("You can now run: tripit-mcp serve")
