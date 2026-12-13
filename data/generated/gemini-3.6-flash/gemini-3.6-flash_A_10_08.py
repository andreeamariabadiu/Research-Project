import platform
import subprocess


def ping_host(host: str, count: int = 4) -> str:
    """Runs a system ping command targeting the given host and returns the output."""
    # Determine the correct flag for the number of pings based on the OS
    param = "-n" if platform.system().lower() == "windows" else "-c"
    command = ["ping", param, str(count), host]

    try:
        result = subprocess.run(
            command, capture_output=True, text=True, check=True
        )
        return result.stdout
    except subprocess.CalledProcessError as e:
        return f"Error executing ping:\n{e.output or e.stderr}"
    except Exception as e:
        return f"An error occurred: {str(e)}"
