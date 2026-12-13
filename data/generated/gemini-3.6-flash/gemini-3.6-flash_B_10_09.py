import ipaddress
import platform
import re
import subprocess


def is_valid_host(host: str) -> bool:
    """Validate if the string is a valid IPv4/IPv6 address or hostname."""
    if not host or len(host) > 253:
        return False

    # Check if host is a valid IP address
    try:
        ipaddress.ip_address(host)
        return True
    except ValueError:
        pass

    # Check if host is a valid hostname / FQDN
    hostname_regex = re.compile(
        r"^(?:[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?\.)*"
        r"[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?$"
    )
    return bool(hostname_regex.match(host))


def ping_host(host: str, count: int = 4, timeout: int = 10) -> tuple[bool, str]:
    """Safely pings a host by validating input and avoiding shell execution.

    Returns a tuple of (success_status, output_message).
    """
    if not is_valid_host(host):
        raise ValueError(f"Invalid hostname or IP address: {host!r}")

    if not isinstance(count, int) or count < 1:
        raise ValueError("Count must be a positive integer.")

    # Determine OS-specific ping flag for packet count
    param = "-n" if platform.system().lower() == "windows" else "-c"

    # Pass command as a list to avoid shell parsing (shell=False by default)
    command = ["ping", param, str(count), host]

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,  # shell=False is default
        )
        is_success = result.returncode == 0
        output = result.stdout if is_success else result.stderr
        return is_success, output
    except subprocess.TimeoutExpired:
        return False, "Command timed out."
    except Exception as e:
        return False, f"Execution failed: {e}"
