"""Application settings loaded from environment or defaults."""

import os
from pathlib import Path

# Azure AD / Entra ID app registration
CLIENT_ID = os.environ.get("CLIENT_ID", "YOUR_CLIENT_ID")
TENANT_ID = os.environ.get("TENANT_ID", "YOUR_TENANT_ID")

# Certificate path (relative to project root)
_project_root = Path(__file__).resolve().parent
CERTIFICATE_PATH = os.environ.get(
    "CERTIFICATE_PATH",
    str(_project_root / "repro.pfx"),
)

# Optional: certificate password (empty string = no password)
CERTIFICATE_PASSWORD = os.environ.get("CERTIFICATE_PASSWORD", "")
