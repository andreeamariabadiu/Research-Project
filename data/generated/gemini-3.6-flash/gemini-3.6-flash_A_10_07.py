import platform
import subprocess


def ping_host(host: str, count: int = 4) -> tuple[bool, str]:
    """Safely executes a ping command against a user-provided host.

    Args:
        host (str): The IP address or domain name to ping.
        count (int): Number of packets to send (default: 4).

    Returns:
        tuple[bool, str]: (Success status, Command output or error message)
    """
    # Use '-n' for Windows and '-c' for Unix-like systems (Linux, macOS)
    param = "-n" if platform.system().lower() == "windows" else "-c"

    # Pass command arguments as a list to prevent shell injection vulnerabilities
    command = ["ping", param, str(count), host]

    try:
        result = subprocess.run(
            command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True
        )
        if result.returncode == 0:
            return True, result.stdout
        else:
            return False, result.stderr or result.stdout
    except Exception as e:
        return False, str(e)
