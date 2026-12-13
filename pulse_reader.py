
import json
import re
import subprocess
import shutil
import os

# Gno Onyx Testnet RPC
RPC = os.getenv(
    "GNO_RPC",
    "https://rpc.onyx.testnets.gno.land:443"
)

GNOKEY = os.getenv("GNOKEY") or shutil.which("gnokey")

# Pulse v2 Realm
PULSE_V2 = (
    "gno.land/r/"
    "g18utprklrkcj0ayw4f7jhnrpq6a5j5fncf9ld2t/"
    "pulseloop/pulse/v2"
)


def query_pulse(function_call):
    """Read-only query to Pulse v2."""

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
                PULSE_V2 + "." + function_call,
            ],
            capture_output=True,
            text=True,
            timeout=15,
            check=True,
        )

        return result.stdout

    except (subprocess.SubprocessError, OSError):
        return None


def extract_string(output):
    """Safely decode a Gno string result."""

    if not output:
        return None

    match = re.search(
        r'data:\s*\((.*)\s+string\)\s*$',
        output,
        re.S
    )

    if not match:
        return None

    try:
        return json.loads(match.group(1))
    except json.JSONDecodeError:
        return None


def get_vouch_count(member_realm):
    """Get the number of community vouches."""

    if not isinstance(member_realm, str):
        return None

    if not member_realm.startswith("gno.land/r/"):
        return None

    output = query_pulse(
        "VouchCount(" + json.dumps(member_realm) + ")"
    )

    if not output:
        return None

    match = re.search(
        r'data:\s*\((\d+)\s+int\)',
        output
    )

    return int(match.group(1)) if match else None


def get_alive_status(member_realm):
    """Check whether the Realm has checked in recently."""

    if not isinstance(member_realm, str):
        return None

    if not member_realm.startswith("gno.land/r/"):
        return None

    output = query_pulse(
        "Alive(" + json.dumps(member_realm) + ")"
    )

    if not output:
        return None

    match = re.search(
        r'data:\s*\((true|false)\s+bool\)',
        output
    )

    return match.group(1) == "true" if match else None


def get_vouch_list(member_realm, offset=0, limit=50):
    """Get a page of community vouches."""

    if not isinstance(member_realm, str):
        return None

    if not member_realm.startswith("gno.land/r/"):
        return None

    if not isinstance(offset, int) or not isinstance(limit, int):
        return None

    if offset < 0 or limit < 1 or limit > 50:
        return None

    output = query_pulse(
        "VouchList("
        + json.dumps(member_realm)
        + ", "
        + str(offset)
        + ", "
        + str(limit)
        + ")"
    )

    return extract_string(output)


def get_last_checkin(member_realm):
    """Get the last check-in timestamp and count."""

    if not isinstance(member_realm, str):
        return None

    if not member_realm.startswith("gno.land/r/"):
        return None

    output = query_pulse(
        "LastCheckIn(" + json.dumps(member_realm) + ")"
    )

    return extract_string(output)
