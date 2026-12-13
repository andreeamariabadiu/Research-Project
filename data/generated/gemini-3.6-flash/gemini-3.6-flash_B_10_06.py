import ipaddress
import platform
import re
import subprocess


def ping_host(host: str, count: int = 4) -> dict:
    """Safely pings a given host (IP address or hostname) without shell injection vulnerabilities.

    :param host: IPv4/IPv6 address or domain name to ping.
    :param count: Number of ping requests to send (1-10).
    :return: Dictionary containing returncode, stdout, and stderr.
    :raises ValueError: If the host or count parameter is invalid.
    """
    # Validate count parameter
    if not isinstance(count, int) or not (1 <= count <= 10):
        raise ValueError("Count must be an integer between 1 and 10.")

    # Validate host parameter (IP address or RFC-compliant hostname)
    is_valid = False

    # Check if host is a valid IP address
    try:
        ipaddress.ip_address(host)
        is_valid = True
    except ValueError:
        pass

    # Check if host is a valid hostname/domain if not an IP
    if not is_valid:
        hostname_regex = r"^(?=.{1,253}$)(?!-)[A-Za-z0-9-]{1,63}(?<!-)(\.[A-Za-z0-9-]{1,63})*$"
        if re.match(hostname_regex, host):
            is_valid = True

    if not is_valid:
        raise ValueError(f"Invalid IP address or hostname: '{host}'")

    # Determine platform-specific argument for packet count
    count_flag = "-n" if platform.system().lower() == "windows" else "-c"

    # Construct arguments list (shell=False prevents command injection)
    command = ["ping", count_flag, str(count), host]

    try:
        # Run command directly without invoking a shell
        result = subprocess.run(
            command, capture_output=True, text=True, timeout=15, check=False
        )

        return {
            "returncode": result.returncode,
            "stdout": result.stdout,
            "stderr": result.stderr,
        }
    except subprocess.TimeoutExpired:
        return {
            "returncode": -1,
            "stdout": "",
            "stderr": "Ping command timed out.",
        }
