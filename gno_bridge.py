import os
import subprocess
import re
import shutil
import urllib.request
import json

GNOKEY = os.getenv("GNOKEY") or shutil.which("gnokey")
RPC = os.getenv(
    "GNO_RPC",
    "https://rpc.onyx.testnets.gno.land:443"
)
REALM = os.getenv(
    "GNO_REALM",
    "gno.land/r/g1fp90ratl6de0d2l6vg0jlrq7dtfvrppk2fwaum/airdroptrust"
)


def get_network_status():
    try:
        url = RPC.rstrip("/") + "/status"

        with urllib.request.urlopen(url, timeout=10) as response:
            result = json.loads(response.read().decode("utf-8"))

        network = result["result"]["node_info"]["network"]

        return {
            "connected": True,
            "network": network
        }

    except Exception:
        return {
            "connected": False,
            "network": "Unavailable"
        }


def get_project_count():
    if not GNOKEY:
        return None

    try:
        result = subprocess.run(
            [
                GNOKEY,
                "query",
                "vm/qeval",
                "-remote",
                RPC,
                "-data",
                REALM + ".GetProjectCount()",
            ],
            capture_output=True,
            text=True,
            timeout=15,
            check=True,
        )

        match = re.search(
            r"data:\s*\((\d+)\s+int\)",
            result.stdout
        )

        return int(match.group(1)) if match else None

    except (subprocess.SubprocessError, OSError):
        return None
