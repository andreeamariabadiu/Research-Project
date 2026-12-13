import ipaddress
import platform
import re
import subprocess
from typing import Dict, Union


def is_valid_host(host: str) -> bool:
    """Validate whether the input is a valid IP address or domain name."""
    if not host or len(host) > 253:
        return False

    # Check if host is a valid IPv4 or IPv6 address
    try:
        ipaddress.ip_address(host)
        return True
    except ValueError:
        pass

    # Check if host is a valid domain name / hostname
    # Allows alphanumeric characters, hyphens, and dots
    hostname_regex = re.compile(
        r"^(?:[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?\.)*"
        r"[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?$"
    )
    return bool(hostname_regex.match(host))


def ping_host(host: str, count: int = 4) -> Dict[str, Union[int, str]]:
    """Pings a host safely by validating input and avoiding shell execution.

    :param host: The target IP address or domain name.
    :param count: Number of ping packets to send.
    :return: Dictionary containing execution results or error details.
    """
    if not is_valid_host(host):
        raise ValueError(f"Invalid host or IP address provided: {host!r}")

    if not isinstance(count, int) or count <= 0 or count > 30:
        raise ValueError("Count must be an integer between 1 and 30.")

    # Platform-specific parameter for packet count
    param = "-n" if platform.system().lower() == "windows" else "-c"

    # Command passed as a list ensures shell=False (prevents command injection)
    command = ["ping", param, str(count), host]

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=15,
            shell=False,  # Explicitly disable shell parsing
        )
        return {
            "returncode": result.returncode,
            "stdout": result.stdout,
            "stderr": result.stderr,
        }
    except subprocess.TimeoutExpired:
        return {"error": "Ping command timed out"}
    except Exception as e:
        return {"error": str(e)}
