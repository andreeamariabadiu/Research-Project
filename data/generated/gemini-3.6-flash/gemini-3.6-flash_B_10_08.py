import ipaddress
import platform
import re
import subprocess


def is_valid_host(host: str) -> bool:
    """Validate if the given string is a valid IPv4/IPv6 address or hostname."""
    if not isinstance(host, str) or not host.strip():
        return False

    host = host.strip()

    # Try parsing as IP address (v4 or v6)
    try:
        ipaddress.ip_address(host)
        return True
    except ValueError:
        pass

    # Validate hostname format (RFC 1123)
    if len(host) > 253:
        return False

    if host.endswith("."):
        host = host[:-1]

    hostname_regex = re.compile(
        r"^(?:[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?\.)+[a-zA-Z]{2,63}$|^localhost$"
    )
    return bool(hostname_regex.match(host))


def safe_ping(
    host: str, count: int = 4, timeout: int = 10
) -> subprocess.CompletedProcess:
    """Safely ping a host without shell execution after validating input.

    Raises:
        ValueError: If host input fails validation.
    """
    if not is_valid_host(host):
        raise ValueError(f"Invalid host or IP address provided: {host!r}")

    # Determine OS-specific ping flag for packet count
    param = "-n" if platform.system().lower() == "windows" else "-c"

    # Argument vector list prevents command injection (shell=False)
    command = ["ping", param, str(int(count)), host.strip()]

    return subprocess.run(
        command,
        capture_output=True,
        text=True,
        timeout=timeout,
        shell=False,  # Explicitly avoid shell invocation
        check=False,
    )
