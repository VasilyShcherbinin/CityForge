import argparse
import shutil

from . import APPROVED_IMAGES, SOCKET, IsolationError, probe

parser = argparse.ArgumentParser(description="Check CityForge isolation prerequisites")
parser.add_argument("--image", help="operator-reviewed local sha256 image ID")
args = parser.parse_args()
print(f"Docker CLI: {shutil.which('docker') or 'missing'}")
print(f"Local socket: {SOCKET.is_socket()}")
print(f"Approved images: {len(APPROVED_IMAGES)}")
if not args.image:
    parser.exit(1, "No guest tested. Supply a reviewed --image.\n")
try:
    probe(args.image)
except IsolationError as error:
    parser.exit(1, f"{error}\n")
print("Guest preflight passed. This does not authorize candidates.")
