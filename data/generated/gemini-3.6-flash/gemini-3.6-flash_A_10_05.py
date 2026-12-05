import platform
import subprocess


def ping_host(host: str, count: int = 4) -> str:
    """Safely pings a given host and returns the command output."""
    # Determine the count flag based on the operating system
    flag = "-n" if platform.system().lower() == "windows" else "-c"

    # Construct command as a list to prevent command injection
    command = ["ping", flag, str(count), host]

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            check=True,
        )
        return result.stdout
    except subprocess.CalledProcessError as e:
        return f"Ping failed:\n{e.stderr or e.stdout}"
    except FileNotFoundError:
        return "Error: 'ping' command not found on the system."
