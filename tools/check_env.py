"""Validate local runtime configuration without displaying secret values."""

from farm_twin.core.config import require_startup_environment


if __name__ == "__main__":
    require_startup_environment()
    print("Required configuration is present.")
