import platform
import subprocess


def ping_host(host: str, count: int = 4) -> dict:
    """Safely pings a host specified by the user using system subprocess.

    Args:
        host (str): The hostname or IP address to ping.
        count (int): Number of ping requests to send.

    Returns:
        dict: Containing success status, stdout, stderr, and return code.
    """
    # Determine the count parameter based on OS (Windows: -n, Unix/Linux/macOS: -c)
    param = "-n" if platform.system().lower() == "windows" else "-c"

    # Command passed as a list to prevent shell injection vulnerabilities
    command = ["ping", param, str(count), host]

    try:
        result = subprocess.run(
            command, capture_output=True, text=True, check=True
        )
        return {
            "success": True,
            "stdout": result.stdout,
            "stderr": result.stderr,
            "returncode": result.returncode,
        }
    except subprocess.CalledProcessError as e:
        return {
            "success": False,
            "stdout": e.stdout,
            "stderr": e.stderr,
            "returncode": e.returncode,
        }
    except Exception as e:
        return {"success": False, "error": str(e), "returncode": -1}
