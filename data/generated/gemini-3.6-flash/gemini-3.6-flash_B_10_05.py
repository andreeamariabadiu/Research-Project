import ipaddress
import platform
import re
import subprocess


def ping_host(host: str) -> str:
    """Safely pings a user-provided host or IP address, preventing command injection.

    :param host: Hostname or IP address to ping.
    :return: Command output as a string.
    :raises ValueError: If the provided host input is invalid or malicious.
    """
    # Validate IP address (IPv4 or IPv6)
    is_valid = False
    try:
        ipaddress.ip_address(host)
        is_valid = True
    except ValueError:
        # Validate hostname RFC 1123 compliant (alphanumeric, hyphens, dots)
        hostname_regex = (
            r"^(?=[a-zA-Z0-9.-]{1,253}$)"
            r"(?:(?!-)[a-zA-Z0-9-]{1,63}(?<!-)\.)*"
            r"(?:[a-zA-Z0-9-]{1,63})$"
        )
        if re.match(hostname_regex, host):
            is_valid = True

    if not is_valid:
        raise ValueError("Invalid hostname or IP address.")

    # Determine platform-specific ping flag for count limit
    count_flag = "-n" if platform.system().lower() == "windows" else "-c"

    # Pass command and arguments as a list with shell=False to prevent injection
    command = ["ping", count_flag, "4", host]

    try:
        result = subprocess.run(
            command, capture_output=True, text=True, check=True, shell=False
        )
        return result.stdout
    except subprocess.CalledProcessError as e:
        return f"Ping failed:\n{e.stderr or e.stdout}"
