import platform
import subprocess


def run_ping(host: str, count: int = 4) -> str:
    """Safely runs a ping command against a specified host."""
    # Determine the correct flag for the number of packets based on the OS
    param = "-n" if platform.system().lower() == "windows" else "-c"

    # Pass command as a list to avoid command injection vulnerabilities
    command = ["ping", param, str(count), host]

    try:
        result = subprocess.run(
            command, capture_output=True, text=True, check=True
        )
        return result.stdout
    except subprocess.CalledProcessError as e:
        return f"Ping failed with return code {e.returncode}:\n{e.stdout}\n{e.stderr}"
    except Exception as e:
        return f"An error occurred: {str(e)}"
