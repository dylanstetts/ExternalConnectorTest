"""Microsoft Graph client factory using certificate-based authentication."""

from __future__ import annotations

from typing import Optional

from azure.identity import CertificateCredential
from msgraph import GraphServiceClient

import settings

# Graph API scopes for client-credentials (app-only) flow
_SCOPES = ["https://graph.microsoft.com/.default"]

_client: Optional[GraphServiceClient] = None


def get_client() -> GraphServiceClient:
    """Return a singleton GraphServiceClient authenticated with the PFX certificate."""
    global _client
    if _client is not None:
        return _client

    password = settings.CERTIFICATE_PASSWORD or None

    credential = CertificateCredential(
        tenant_id=settings.TENANT_ID,
        client_id=settings.CLIENT_ID,
        certificate_path=settings.CERTIFICATE_PATH,
        password=password,
    )

    _client = GraphServiceClient(credentials=credential, scopes=_SCOPES)
    return _client
