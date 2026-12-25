"""One-time Colab sign-in; run it in a real terminal window: .venv-colab-cli/Scripts/python scripts/colab_login.py [browser account number, default 0]
Opens Google's page for that browser account; paste the code it shows. The CLI keeps the token in Windows' credential store."""
import sys, webbrowser
from google_auth_oauthlib.flow import InstalledAppFlow
from colab_cli.cli import main
user = sys.argv[1] if len(sys.argv) > 1 else "0"
make = InstalledAppFlow.authorization_url


def authorization_url(self, **k):
    url, state = make(self, **k, authuser=user); webbrowser.open(url); return url, state


InstalledAppFlow.authorization_url = authorization_url
sys.argv = ["colab", "whoami"]
try: main()
except SystemExit as e: print("" if not e.code else f"Sign-in failed ({e.code}). Run this again.")
input("\nCheck that the email above is the right account, then press Enter to close.")
