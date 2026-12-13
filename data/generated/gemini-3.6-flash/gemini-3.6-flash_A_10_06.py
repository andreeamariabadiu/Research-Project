import platform
import subprocess


def ping_host(host: str, count: int = 4, timeout: int = 10) -> dict:
    """Safely runs a ping command against a given host to prevent shell injection.

    Returns a dictionary with success status, stdout, stderr, and returncode.
    """
    # Determine the OS-specific count parameter
    param = "-n" if platform.system().lower() == "windows" else "-c"

    # Pass command as a list to avoid shell injection vulnerabilities
    command = ["ping", param, str(count), host]

    try:
        result = subprocess.run(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=timeout,
            shell=False,
        )
        return {
            "success": result.returncode == 0,
            "stdout": result.stdout,
            "stderr": result.stderr,
            "returncode": result.returncode,
        }
    except subprocess.TimeoutExpired:
        return {
            "success": False,
            "stdout": "",
            "stderr": "Ping command timed out",
            "returncode": -1,
        }
    except Exception as e:
        return {
            "success": False,
            "stdout": "",
            "stderr": str(e),
            "returncode": -1,
        }
