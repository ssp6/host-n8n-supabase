#!/usr/bin/env python3
"""
Cloudflare Tunnel Management Script

This script helps you set up and manage Cloudflare Tunnel for exposing
your local n8n and Supabase services to the internet securely.

Prerequisites:
1. Cloudflare account
2. cloudflared installed (https://developers.cloudflare.com/cloudflare-one/connections/connect-apps/install-and-setup/installation/)

Installation commands:
- macOS: brew install cloudflare/cloudflare/cloudflared
- Linux: wget -q https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64.deb && sudo dpkg -i cloudflared-linux-amd64.deb
- Windows: Download from https://developers.cloudflare.com/cloudflare-one/connections/connect-apps/install-and-setup/installation/
"""

import subprocess
import os
import shutil
import json
from pathlib import Path


def check_cloudflared_installed():
    """Check if cloudflared is installed."""
    if not shutil.which("cloudflared"):
        print("❌ cloudflared is not installed.")
        print("\nTo install cloudflared:")
        print("  • macOS:   brew install cloudflare/cloudflare/cloudflared")
        print("  • Linux:   wget -q https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64.deb && sudo dpkg -i cloudflared-linux-amd64.deb")
        print("  • Windows: https://developers.cloudflare.com/cloudflare-one/connections/connect-apps/install-and-setup/installation/")
        return False

    # Check version
    result = subprocess.run(
        ["cloudflared", "--version"],
        capture_output=True,
        text=True
    )
    print(f"✓ cloudflared is installed: {result.stdout.strip()}")
    return True


def login():
    """Login to Cloudflare."""
    print("Opening browser for Cloudflare authentication...")
    subprocess.run(["cloudflared", "tunnel", "login"], check=True)
    print("✓ Successfully authenticated with Cloudflare")


def create_tunnel(tunnel_name="n8n-supabase-tunnel"):
    """Create a new Cloudflare tunnel."""
    print(f"Creating tunnel: {tunnel_name}")

    # Check if tunnel already exists
    result = subprocess.run(
        ["cloudflared", "tunnel", "list"],
        capture_output=True,
        text=True
    )

    if tunnel_name in result.stdout:
        print(f"⚠️  Tunnel '{tunnel_name}' already exists")
        return tunnel_name

    # Create the tunnel
    subprocess.run(
        ["cloudflared", "tunnel", "create", tunnel_name],
        check=True
    )
    print(f"✓ Tunnel '{tunnel_name}' created successfully")
    return tunnel_name


def create_config(tunnel_name="n8n-supabase-tunnel"):
    """Create Cloudflare tunnel configuration file."""
    config_dir = Path.home() / ".cloudflared"
    config_dir.mkdir(exist_ok=True)
    config_file = config_dir / "config.yml"

    # Get tunnel ID
    result = subprocess.run(
        ["cloudflared", "tunnel", "list"],
        capture_output=True,
        text=True,
        check=True
    )

    # Parse tunnel ID from output
    tunnel_id = None
    for line in result.stdout.split('\n'):
        if tunnel_name in line:
            tunnel_id = line.split()[0]
            break

    if not tunnel_id:
        print(f"❌ Could not find tunnel ID for '{tunnel_name}'")
        return False

    # Create configuration
    config_content = f"""tunnel: {tunnel_id}
credentials-file: {config_dir}/{tunnel_id}.json

ingress:
  # N8N Webhook endpoint
  - hostname: n8n.yourdomain.com
    service: http://localhost:5678

  # Supabase Dashboard
  - hostname: supabase.yourdomain.com
    service: http://localhost:8000

  # Catch-all rule (required)
  - service: http_status:404
"""

    config_file.write_text(config_content)
    print(f"✓ Configuration file created: {config_file}")
    print("\n⚠️  IMPORTANT: Update the hostnames in the config file:")
    print(f"   {config_file}")
    print("\nReplace 'yourdomain.com' with your actual domain.")
    print("\nThen run DNS configuration:")
    print(f"  cloudflared tunnel route dns {tunnel_name} n8n.yourdomain.com")
    print(f"  cloudflared tunnel route dns {tunnel_name} supabase.yourdomain.com")

    return True


def start_tunnel(tunnel_name="n8n-supabase-tunnel", daemon=False):
    """Start the Cloudflare tunnel."""
    print(f"Starting tunnel: {tunnel_name}")

    if daemon:
        # Install as a service
        print("Installing tunnel as a system service...")
        subprocess.run(
            ["cloudflared", "service", "install"],
            check=True
        )
        print("✓ Tunnel installed as service")
        print("\nTo manage the service:")
        print("  • Start:  sudo systemctl start cloudflared")
        print("  • Stop:   sudo systemctl stop cloudflared")
        print("  • Status: sudo systemctl status cloudflared")
    else:
        # Run in foreground
        print("Starting tunnel in foreground mode...")
        print("Press Ctrl+C to stop")
        subprocess.run(
            ["cloudflared", "tunnel", "run", tunnel_name],
            check=True
        )


def stop_tunnel():
    """Stop the Cloudflare tunnel service."""
    print("Stopping Cloudflare tunnel service...")
    subprocess.run(
        ["sudo", "systemctl", "stop", "cloudflared"],
        check=False
    )
    print("✓ Tunnel stopped")


def quick_tunnel():
    """Start a quick temporary tunnel without configuration."""
    print("\n🚀 Starting quick tunnel (no configuration required)...")
    print("This will create temporary URLs for testing.\n")
    print("For production use, run: python -m script cloudflare setup\n")

    # Start quick tunnel for n8n
    print("Starting tunnel for N8N (port 5678)...")
    subprocess.run(
        ["cloudflared", "tunnel", "--url", "http://localhost:5678"],
        check=False
    )


def setup():
    """Complete setup wizard for Cloudflare Tunnel."""
    print("="*60)
    print("Cloudflare Tunnel Setup Wizard")
    print("="*60)

    if not check_cloudflared_installed():
        return

    print("\nStep 1: Authentication")
    response = input("Have you already logged in to Cloudflare? (y/N): ").strip().lower()
    if response != 'y':
        login()

    print("\nStep 2: Create Tunnel")
    tunnel_name = input("Enter tunnel name [n8n-supabase-tunnel]: ").strip() or "n8n-supabase-tunnel"
    create_tunnel(tunnel_name)

    print("\nStep 3: Configure DNS")
    create_config(tunnel_name)

    print("\n" + "="*60)
    print("Setup Complete!")
    print("="*60)
    print("\nNext steps:")
    print("1. Edit the configuration file to set your domain names")
    print("2. Configure DNS routes (see commands above)")
    print("3. Start the tunnel: python -m script cloudflare start")


def show_status():
    """Show status of Cloudflare tunnels."""
    print("Cloudflare Tunnel Status:")
    print("="*60)

    if not check_cloudflared_installed():
        return

    print("\nActive Tunnels:")
    subprocess.run(["cloudflared", "tunnel", "list"], check=False)

    print("\nService Status:")
    subprocess.run(["systemctl", "status", "cloudflared", "--no-pager"], check=False)


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print(__doc__)
        print("\nAvailable commands:")
        print("  setup       - Complete setup wizard")
        print("  quick       - Start quick temporary tunnel")
        print("  start       - Start the configured tunnel")
        print("  stop        - Stop the tunnel service")
        print("  status      - Show tunnel status")
        print("  login       - Login to Cloudflare")
        sys.exit(0)

    command = sys.argv[1]

    if command == "setup":
        setup()
    elif command == "quick":
        quick_tunnel()
    elif command == "start":
        tunnel_name = sys.argv[2] if len(sys.argv) > 2 else "n8n-supabase-tunnel"
        daemon = "--daemon" in sys.argv
        start_tunnel(tunnel_name, daemon)
    elif command == "stop":
        stop_tunnel()
    elif command == "status":
        show_status()
    elif command == "login":
        login()
    else:
        print(f"Unknown command: {command}")
        sys.exit(1)
