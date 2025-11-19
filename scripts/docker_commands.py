import os
import subprocess
import time
import requests
from scripts.utils import run_command, check_docker_installed, check_required_ports

def check_project_running(project_prefix):
    """Check if containers with the given project prefix are running."""
    try:
        # List all containers in JSON format
        result = subprocess.run(
            ["docker", "ps", "--format", "{{.Names}}"],
            capture_output=True,
            text=True,
            check=True
        )
        container_names = result.stdout.strip().split('\n')
        return any(project_prefix in name for name in container_names if name)
    except subprocess.CalledProcessError:
        return False

def wait_for_service(url, service_name, max_retries=30, delay=2):
    """Wait for a service to become healthy."""
    print(f"Waiting for {service_name} to be ready...")
    for i in range(max_retries):
        try:
            response = requests.get(url, timeout=5)
            if response.status_code < 500:  # Service is responding
                print(f"✓ {service_name} is ready!")
                return True
        except requests.exceptions.RequestException:
            pass

        if i < max_retries - 1:
            print(f"  Attempt {i+1}/{max_retries}... waiting {delay}s")
            time.sleep(delay)

    print(f"⚠️  Warning: {service_name} did not respond within expected time")
    return False

def verify_docker_health(project_name):
    """Verify that Docker containers are healthy."""
    print("\nVerifying container health...")
    result = subprocess.run(
        ["docker", "ps", "--filter", f"name={project_name}", "--format", "{{.Names}}: {{.Status}}"],
        capture_output=True,
        text=True,
        check=True
    )

    if result.stdout.strip():
        print("Container status:")
        for line in result.stdout.strip().split('\n'):
            print(f"  {line}")

    return True

def start():
    """Start the project."""
    # Pre-flight checks
    check_docker_installed()

    # Validate environment variables
    from scripts.validate_env import validate_env_file
    if not validate_env_file():
        print("\n❌ Environment validation failed. Please fix the issues above.")
        return

    check_required_ports()

    project_name = os.getenv('PROJECT_NAME')
    if not project_name:
        print("Error: PROJECT_NAME not found in environment")
        print("Please make sure you have a .env file with PROJECT_NAME defined")
        print("You can create one by running: python -m script update_env")
        return

    # Check if either n8n or supabase services are already running
    if check_project_running(f"{project_name}_n8n") or check_project_running(f"{project_name}_supabase"):
        print(f"\nProject '{project_name}' is already running!")
        print("To stop it, run: python -m script stop")
        print("To see running containers: docker ps")
        return
    
    # Start Supabase services with project name
    print("Starting Supabase...")
    run_command([
        "docker", "compose",
        "-f", "supabase/docker/docker-compose.yml",
        "-p", f"{project_name}_supabase",
        "up", "-d"
    ])

    # Start n8n services with project name
    print("Starting n8n...")
    run_command([
        "docker", "compose",
        "-p", f"{project_name}_n8n",
        "up", "-d"
    ])

    print("\n" + "="*60)
    print("Services started!")
    print("="*60)

    # Verify health
    verify_docker_health(project_name)

    # Wait for services to be ready
    print("\nChecking service availability...")
    wait_for_service("http://localhost:8000/api/health", "Supabase")
    wait_for_service("http://localhost:5678/healthz", "N8N")

    print("\n" + "="*60)
    print("✓ All services are ready!")
    print("="*60)
    print("\nAccess your services at:")
    print("  • N8N:                 http://localhost:5678")
    print("  • Supabase Dashboard:  http://localhost:8000")
    print("  • Supabase (from N8N): http://host.docker.internal:8000")
    print("\nQuick commands:")
    print("  • Stop services:  python -m script stop")
    print("  • View logs:      docker logs -f n8n")
    print("  • View status:    docker ps")
    print("="*60 + "\n")


def stop():
    """Stop the project."""
    project_name = os.getenv('PROJECT_NAME')
    if not project_name:
        print("Error: PROJECT_NAME not found in environment")
        print("Please make sure you have a .env file with PROJECT_NAME defined")
        print("You can create one by running: python -m script update_env")
        return
    
    print("Stopping n8n services...")
    run_command([
        "docker", "compose",
        "-p", f"{project_name}_n8n",
        "down"
    ], ignore_errors=True)

    print("Stopping Supabase services...")
    run_command([
        "docker", "compose",
        "-f", "supabase/docker/docker-compose.yml",
        "-p", f"{project_name}_supabase",
        "down"
    ], ignore_errors=True)

    print("\nAll services stopped!") 