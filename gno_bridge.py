import os
import subprocess
import re
import shutil

GNOKEY = os.getenv("GNOKEY") or shutil.which("gnokey")
RPC = os.getenv("GNO_RPC", "tcp://127.0.0.1:26657")
REALM = os.getenv("GNO_REALM", "gno.land/r/dev/airdropregistry")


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
