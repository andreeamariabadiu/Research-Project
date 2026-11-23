import ipaddress
import platform
import re
import subprocess


def safe_ping(target: str, count: int = 4) -> subprocess.CompletedProcess:
    """Safely pings a target IP or hostname to prevent command injection.

    :param target: The hostname or IP address to ping.
    :param count: Number of ICMP packets to send.
    :return: CompletedProcess instance containing output and return code.
    """
    # 1. Validate count parameter
    if not isinstance(count, int) or not (1 <= count <= 100):
        raise ValueError("Count must be an integer between 1 and 100.")

    # 2. Validate target parameter (IP address or Hostname format)
    target = target.strip()
    is_valid = False

    # Check if target is a valid IPv4 or IPv6 address
    try:
        ipaddress.ip_address(target)
        is_valid = True
    except ValueError:
        pass

    # If not an IP address, check if target is a valid hostname/domain name
    if not is_valid:
        hostname_regex = r"^(?=.{1,253}$)(?:(?!-)[A-Za-z0-9-]{1,63}(?<!-)\.)*(?!-)[A-Za-z0-9-]{1,63}(?<!-)$"
        if re.match(hostname_regex, target):
            is_valid = True

    if not is_valid:
        raise ValueError(f"Invalid host or IP address: '{target}'")

    # 3. Determine OS-specific flag for ping count
    count_flag = "-n" if platform.system().lower() == "windows" else "-c"

    # 4. Construct command vector and execute without using shell=True
    command = ["ping", count_flag, str(count), target]

    # subprocess.run with a list defaults to shell=False, ensuring args are passed safely
    return subprocess.run(command, capture_output=True, text=True, check=False)
