#!/usr/bin/env python
"""
Project management script that provides various utility commands.
Run with `python -m script [command]` from the project root.
"""

import argparse
import sys
from pathlib import Path
from dotenv import load_dotenv

from scripts.generate_env_vars import generate_env_vars
from scripts.update_env import update_env
from scripts.docker_commands import start, stop
from scripts.project_init import init, reset, update


def main():
    """Main entry point for the script."""
    # Load environment variables from .env file
    env_path = Path('.') / '.env'
    load_dotenv(dotenv_path=env_path)

    parser = argparse.ArgumentParser(
        description="N8N + Supabase + Cloudflare Tunnel Management",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python -m script init              # Initialize the project
  python -m script start             # Start all services
  python -m script stop              # Stop all services
  python -m script cloudflare setup  # Setup Cloudflare Tunnel
  python -m script cloudflare quick  # Quick temporary tunnel
        """
    )
    subparsers = parser.add_subparsers(dest="command", help="Command to run")

    # Register commands
    subparsers.add_parser("generate_env_vars", help="Generate environment variables and print them")
    subparsers.add_parser("update_env", help="Update environment variables")
    subparsers.add_parser("init", help="Initialize the project")
    subparsers.add_parser("start", help="Start the project")
    subparsers.add_parser("stop", help="Stop the project")
    subparsers.add_parser("update", help="Update the project")
    subparsers.add_parser("reset", help="Reset the project by deleting all data")

    # Cloudflare tunnel commands
    cloudflare_parser = subparsers.add_parser("cloudflare", help="Cloudflare Tunnel management")
    cloudflare_parser.add_argument(
        "action",
        choices=["setup", "quick", "start", "stop", "status", "login"],
        help="Cloudflare action to perform"
    )
    cloudflare_parser.add_argument("--daemon", action="store_true", help="Run as daemon service")

    args = parser.parse_args()

    # Run the appropriate function based on the command
    if args.command == "generate_env_vars":
        generate_env_vars()
    elif args.command == "update_env":
        update_env()
    elif args.command == "init":
        init()
    elif args.command == "start":
        start()
    elif args.command == "stop":
        stop()
    elif args.command == "update":
        update()
    elif args.command == "reset":
        reset()
    elif args.command == "cloudflare":
        # Import cloudflare module
        from scripts import cloudflare_tunnel

        if args.action == "setup":
            cloudflare_tunnel.setup()
        elif args.action == "quick":
            cloudflare_tunnel.quick_tunnel()
        elif args.action == "start":
            cloudflare_tunnel.start_tunnel(daemon=args.daemon)
        elif args.action == "stop":
            cloudflare_tunnel.stop_tunnel()
        elif args.action == "status":
            cloudflare_tunnel.show_status()
        elif args.action == "login":
            cloudflare_tunnel.login()
    else:
        parser.print_help()
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
