import json
import os
import stat
import webbrowser
from pathlib import Path

from authlib.integrations.httpx_client import OAuth1Client
from dotenv import load_dotenv

CREDENTIALS_PATH = Path.home() / ".tripit_mcp" / "credentials.json"


def load_credentials() -> dict:
    load_dotenv()
    consumer_key = os.environ.get("TRIPIT_CONSUMER_KEY")
    consumer_secret = os.environ.get("TRIPIT_CONSUMER_SECRET")
    access_token = os.environ.get("TRIPIT_ACCESS_TOKEN")
    access_token_secret = os.environ.get("TRIPIT_ACCESS_TOKEN_SECRET")

    if all([consumer_key, consumer_secret, access_token, access_token_secret]):
        return {
            "consumer_key": consumer_key,
            "consumer_secret": consumer_secret,
            "access_token": access_token,
            "access_token_secret": access_token_secret,
        }

    if CREDENTIALS_PATH.exists():
        with open(CREDENTIALS_PATH) as f:
            return json.load(f)

    raise RuntimeError(
        "No TripIt credentials found. Set environment variables "
        "(TRIPIT_CONSUMER_KEY, TRIPIT_CONSUMER_SECRET, TRIPIT_ACCESS_TOKEN, "
        "TRIPIT_ACCESS_TOKEN_SECRET) or run 'tripit-mcp setup'."
    )


def run_oauth_setup():
    load_dotenv()
    consumer_key = os.environ.get("TRIPIT_CONSUMER_KEY") or input("Enter TripIt Consumer Key: ").strip()
    consumer_secret = os.environ.get("TRIPIT_CONSUMER_SECRET") or input("Enter TripIt Consumer Secret: ").strip()

    # Step 1: Get request token
    client = OAuth1Client(
        client_id=consumer_key,
        client_secret=consumer_secret,
    )
    request_token = client.fetch_request_token("https://api.tripit.com/oauth/request_token")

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
    access_token_resp = client.fetch_access_token("https://api.tripit.com/oauth/access_token")

    # Step 4: Save credentials
    credentials = {
        "consumer_key": consumer_key,
        "consumer_secret": consumer_secret,
        "access_token": access_token_resp["oauth_token"],
        "access_token_secret": access_token_resp["oauth_token_secret"],
    }

    CREDENTIALS_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(CREDENTIALS_PATH, "w") as f:
        json.dump(credentials, f, indent=2)
    os.chmod(CREDENTIALS_PATH, stat.S_IRUSR | stat.S_IWUSR)

    print(f"\nCredentials saved to {CREDENTIALS_PATH}")
    print("You can now run: tripit-mcp serve")
