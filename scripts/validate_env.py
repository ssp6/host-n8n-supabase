#!/usr/bin/env python3
"""
Environment variable validation script.

Validates that all required environment variables are properly set
before starting services.
"""

import os
import re
from pathlib import Path


class EnvValidator:
    """Environment variable validator."""

    # Required variables and their validation rules
    REQUIRED_VARS = {
        'PROJECT_NAME': {
            'pattern': r'^[\w\-]+$',
            'min_length': 3,
            'description': 'Project name (alphanumeric and hyphens)'
        },
        'N8N_POSTGRES_PASSWORD': {
            'min_length': 16,
            'description': 'N8N PostgreSQL password (min 16 chars)'
        },
        'N8N_ENCRYPTION_KEY': {
            'min_length': 32,
            'description': 'N8N encryption key (min 32 chars)'
        },
        'N8N_USER_MANAGEMENT_JWT_SECRET': {
            'min_length': 32,
            'description': 'N8N JWT secret (min 32 chars)'
        },
        'POSTGRES_PASSWORD': {
            'min_length': 20,
            'description': 'Supabase PostgreSQL password (min 20 chars)'
        },
        'JWT_SECRET': {
            'min_length': 32,
            'description': 'Supabase JWT secret (min 32 chars)'
        },
        'ANON_KEY': {
            'min_length': 100,
            'description': 'Supabase anonymous key (JWT token)'
        },
        'SERVICE_ROLE_KEY': {
            'min_length': 100,
            'description': 'Supabase service role key (JWT token)'
        },
        'DASHBOARD_PASSWORD': {
            'min_length': 8,
            'description': 'Supabase dashboard password (min 8 chars)'
        },
        'SECRET_KEY_BASE': {
            'min_length': 40,
            'description': 'Supabase secret key base (min 40 chars)'
        },
        'VAULT_ENC_KEY': {
            'pattern': r'^[a-fA-F0-9]{32}$',
            'description': 'Vault encryption key (32 hex chars)'
        }
    }

    # Insecure default values that should be changed
    INSECURE_DEFAULTS = [
        'generate',
        'your-super-secret-and-long-postgres-password',
        'your-super-secret-jwt-token-with-at-least-32-characters-long',
        'this_password_is_insecure_and_should_be_updated',
        'your-encryption-key-32-chars-exactly'
    ]

    def __init__(self):
        self.errors = []
        self.warnings = []

    def validate_var(self, var_name, rules):
        """Validate a single environment variable."""
        value = os.getenv(var_name)

        # Check if variable exists
        if not value:
            self.errors.append(f"❌ {var_name}: Not set - {rules.get('description', 'Required')}")
            return False

        # Check if it's an insecure default
        if value in self.INSECURE_DEFAULTS:
            self.errors.append(f"❌ {var_name}: Using insecure default value '{value}'")
            return False

        # Check minimum length
        if 'min_length' in rules and len(value) < rules['min_length']:
            self.errors.append(
                f"❌ {var_name}: Too short (min {rules['min_length']} chars, got {len(value)})"
            )
            return False

        # Check pattern
        if 'pattern' in rules and not re.match(rules['pattern'], value):
            self.errors.append(
                f"❌ {var_name}: Invalid format - {rules.get('description', 'Pattern mismatch')}"
            )
            return False

        return True

    def validate_ports(self):
        """Validate port configurations."""
        port_vars = {
            'N8N_PORT': 5678,
            'N8N_POSTGRES_PORT_EXTERNAL': 5439
        }

        for var_name, default in port_vars.items():
            value = os.getenv(var_name, str(default))
            try:
                port = int(value)
                if port < 1024 or port > 65535:
                    self.warnings.append(
                        f"⚠️  {var_name}: Port {port} is outside typical range (1024-65535)"
                    )
            except ValueError:
                self.errors.append(f"❌ {var_name}: Invalid port number '{value}'")

    def validate_demo_tokens(self):
        """Check for demo JWT tokens that should be replaced."""
        demo_token_prefix = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyAgCiAgICAicm9sZSI6ICJhbm9u"

        anon_key = os.getenv('ANON_KEY', '')
        service_key = os.getenv('SERVICE_ROLE_KEY', '')

        if anon_key.startswith(demo_token_prefix):
            self.warnings.append(
                "⚠️  ANON_KEY: Using demo token. Generate new tokens with 'python -m script update_env'"
            )

        if service_key.startswith(demo_token_prefix):
            self.warnings.append(
                "⚠️  SERVICE_ROLE_KEY: Using demo token. Generate new tokens with 'python -m script update_env'"
            )

    def validate_all(self):
        """Run all validations."""
        print("Validating environment variables...")
        print("="*60)

        # Validate required variables
        for var_name, rules in self.REQUIRED_VARS.items():
            self.validate_var(var_name, rules)

        # Validate ports
        self.validate_ports()

        # Check for demo tokens
        self.validate_demo_tokens()

        # Print results
        if self.errors:
            print("\n❌ VALIDATION FAILED\n")
            for error in self.errors:
                print(f"  {error}")

        if self.warnings:
            print("\n⚠️  WARNINGS\n")
            for warning in self.warnings:
                print(f"  {warning}")

        if not self.errors and not self.warnings:
            print("✓ All environment variables are valid!\n")
            return True

        if not self.errors:
            print("\n✓ Validation passed with warnings\n")
            return True

        print("\n" + "="*60)
        print("Fix the errors above before starting services.")
        print("Run: python -m script update_env")
        print("="*60 + "\n")
        return False


def validate_env_file():
    """Validate environment variables from .env file."""
    env_file = Path('.env')

    if not env_file.exists():
        print("❌ .env file not found!")
        print("\nRun: python -m script init")
        return False

    # Load .env file
    from dotenv import load_dotenv
    load_dotenv(dotenv_path=env_file)

    validator = EnvValidator()
    return validator.validate_all()


if __name__ == "__main__":
    import sys
    sys.exit(0 if validate_env_file() else 1)
