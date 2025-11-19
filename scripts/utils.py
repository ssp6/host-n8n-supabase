import subprocess
import shutil
import socket

def check_docker_installed():
    """Check if Docker and Docker Compose are installed."""
    if not shutil.which("docker"):
        raise RuntimeError(
            "Docker is not installed or not in PATH.\n"
            "Please install Docker Desktop from https://www.docker.com/products/docker-desktop"
        )

    # Check for docker compose (new plugin-based command)
    result = subprocess.run(
        ["docker", "compose", "version"],
        capture_output=True,
        text=True
    )

    if result.returncode != 0:
        raise RuntimeError(
            "Docker Compose is not available.\n"
            "Please ensure Docker Desktop is properly installed and running."
        )

    return True

def check_port_available(port, service_name="Service"):
    """Check if a port is available."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        sock.bind(("127.0.0.1", port))
        sock.close()
        return True
    except OSError:
        print(f"⚠️  Warning: Port {port} is already in use (required for {service_name})")
        return False

def check_required_ports():
    """Check if all required ports are available."""
    ports_to_check = [
        (5678, "N8N"),
        (8000, "Supabase Dashboard"),
        (5439, "PostgreSQL External")
    ]

    unavailable_ports = []
    for port, service in ports_to_check:
        if not check_port_available(port, service):
            unavailable_ports.append((port, service))

    if unavailable_ports:
        print("\n⚠️  The following ports are in use:")
        for port, service in unavailable_ports:
            print(f"   - Port {port} ({service})")
        print("\nYou can:")
        print("1. Stop the services using these ports")
        print("2. Run 'python -m script stop' to stop existing containers")
        print("3. Change the port configuration in .env file")
        response = input("\nContinue anyway? (y/N): ").strip().lower()
        if response != 'y':
            raise RuntimeError("Startup cancelled due to port conflicts")

    return True

def run_command(cmd, cwd=None, ignore_errors=False):
    """Run a shell command and print it."""
    print("Running:", " ".join(cmd) if isinstance(cmd, list) else cmd)
    try:
        return subprocess.run(
            cmd,
            cwd=cwd,
            shell=isinstance(cmd, str),
            check=not ignore_errors,
            capture_output=False
        )
    except subprocess.CalledProcessError as e:
        if not ignore_errors:
            raise e
        return None  # Fix: Return None when errors are ignored