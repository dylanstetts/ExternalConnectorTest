#!/usr/bin/env python3
"""CLI tool to ingest ServiceNow-like records into Microsoft 365 via Graph External Connectors."""

import argparse
import asyncio
import json
import re
import sys
import time
from pathlib import Path

from msgraph.generated.models.external_connectors.external_item import ExternalItem
from msgraph.generated.models.external_connectors.external_item_content import ExternalItemContent
from msgraph.generated.models.external_connectors.external_item_content_type import ExternalItemContentType
from msgraph.generated.models.external_connectors.acl import Acl
from msgraph.generated.models.external_connectors.acl_type import AclType
from msgraph.generated.models.external_connectors.access_type import AccessType
from msgraph.generated.models.external_connectors.properties import Properties

from graph_client import get_client
from connection_config import (
    CONNECTIONS,
    BUSINESS_CI_CONNECTION_ID,
    REQUESTED_ITEM_CONNECTION_ID,
)

PROJECT_ROOT = Path(__file__).resolve().parent

# Synthetic ServiceNow base URL (no live instance required)
SERVICENOW_BASE = "https://contoso.service-now.com"

# ── helpers ──────────────────────────────────────────────────────────────────

def _sanitize_item_id(raw: str) -> str:
    """External item IDs must be alphanumeric (plus limited punctuation), ≤128 chars."""
    sanitized = re.sub(r"[^A-Za-z0-9_\-]", "_", raw)
    return sanitized[:128]


def _build_ci_content(record: dict) -> str:
    """Compose a full-text content block for a Business CI record."""
    lines = [
        f"Configuration Item: {record['name']}",
        f"CI ID: {record['ci_id']}",
        f"Class: {record['ci_class']}",
        f"Environment: {record['environment']}",
        f"Status: {record['status']}",
        f"Assigned To: {record['assigned_to']}",
        f"Department: {record['department']}",
        f"Location: {record['location']}",
        f"Description: {record['description']}",
    ]
    return "\n".join(lines)


def _build_ritm_content(record: dict) -> str:
    """Compose a full-text content block for a Requested Item record."""
    lines = [
        f"Requested Item: {record['ritm_number']}",
        f"Short Description: {record['short_description']}",
        f"Request Number: {record['request_number']}",
        f"Requested For: {record['requested_for']}",
        f"Opened By: {record['opened_by']}",
        f"Priority: {record['priority']}",
        f"State: {record['state']}",
        f"Category: {record['category']}",
        f"Assigned To: {record['assigned_to']}",
        f"Description: {record['description']}",
    ]
    return "\n".join(lines)


def _build_ci_item(record: dict) -> ExternalItem:
    item_id = _sanitize_item_id(record["ci_id"])
    url = f"{SERVICENOW_BASE}/nav_to.do?uri=cmdb_ci.do%3Fsys_id%3D{record['ci_id']}"
    return ExternalItem(
        id=item_id,
        acl=[
            Acl(
                type=AclType.Everyone,
                value="everyone",
                access_type=AccessType.Grant,
            )
        ],
        properties=Properties(
            additional_data={
                "ciId": record["ci_id"],
                "name": record["name"],
                "ciClass": record["ci_class"],
                "environment": record["environment"],
                "status": record["status"],
                "assignedTo": record["assigned_to"],
                "department": record["department"],
                "location": record["location"],
                "description": record["description"],
                "lastUpdated": record["last_updated"],
                "url": url,
            }
        ),
        content=ExternalItemContent(
            type=ExternalItemContentType.Text,
            value=_build_ci_content(record),
        ),
    )


def _build_ritm_item(record: dict) -> ExternalItem:
    item_id = _sanitize_item_id(record["ritm_number"])
    url = f"{SERVICENOW_BASE}/nav_to.do?uri=sc_req_item.do%3Fsys_id%3D{record['ritm_number']}"

    additional_data: dict = {
        "ritmNumber": record["ritm_number"],
        "shortDescription": record["short_description"],
        "requestNumber": record["request_number"],
        "requestedFor": record["requested_for"],
        "openedBy": record["opened_by"],
        "priority": record["priority"],
        "state": record["state"],
        "category": record["category"],
        "assignedTo": record["assigned_to"],
        "openedAt": record["opened_at"],
        "description": record["description"],
        "url": url,
    }
    if record.get("closed_at"):
        additional_data["closedAt"] = record["closed_at"]

    return ExternalItem(
        id=item_id,
        acl=[
            Acl(
                type=AclType.Everyone,
                value="everyone",
                access_type=AccessType.Grant,
            )
        ],
        properties=Properties(additional_data=additional_data),
        content=ExternalItemContent(
            type=ExternalItemContentType.Text,
            value=_build_ritm_content(record),
        ),
    )


# ── commands ─────────────────────────────────────────────────────────────────

async def cmd_create():
    """Create both external connections."""
    client = get_client()
    for conn_id, cfg in CONNECTIONS.items():
        print(f"Creating connection '{conn_id}'...")
        await client.external.connections.post(body=cfg["connection"])
        print(f"  ✓ Connection '{conn_id}' created.")
    print("Done.")


async def cmd_schema():
    """Register schemas on both connections. Schema provisioning is async on the
    server side — the connection transitions from Draft → Ready once complete."""
    client = get_client()
    for conn_id, cfg in CONNECTIONS.items():
        print(f"Registering schema on '{conn_id}'...")
        await (
            client.external
            .connections.by_external_connection_id(conn_id)
            .schema.patch(body=cfg["schema"])
        )
        print(f"  ✓ Schema submitted for '{conn_id}' (provisioning is async).")
    print("Done. Use 'python ingest.py status' to check when connections are Ready.")


async def cmd_ingest():
    """Load records from JSON and push them as external items."""
    client = get_client()

    for conn_id, cfg in CONNECTIONS.items():
        data_path = PROJECT_ROOT / cfg["data_file"]
        records = json.loads(data_path.read_text())
        print(f"Ingesting {len(records)} items into '{conn_id}'...")

        builder_fn = _build_ci_item if conn_id == BUSINESS_CI_CONNECTION_ID else _build_ritm_item

        for i, record in enumerate(records, 1):
            item = builder_fn(record)
            for attempt in range(1, 4):
                try:
                    await (
                        client.external
                        .connections.by_external_connection_id(conn_id)
                        .items.by_external_item_id(item.id)
                        .put(body=item)
                    )
                    print(f"  [{i}/{len(records)}] {item.id}")
                    break
                except Exception as exc:
                    err_msg = str(exc)
                    # Respect 429 Retry-After
                    if "429" in err_msg or "throttl" in err_msg.lower():
                        wait = 30 * attempt
                        print(f"  ⏳ Throttled on {item.id}, retrying in {wait}s (attempt {attempt}/3)...")
                        time.sleep(wait)
                    else:
                        print(f"  ✗ Failed to ingest {item.id}: {exc}")
                        break

    print("Done.")


async def cmd_status():
    """Check the state of both connections."""
    client = get_client()
    for conn_id in CONNECTIONS:
        try:
            conn = await (
                client.external
                .connections.by_external_connection_id(conn_id)
                .get()
            )
            print(f"Connection: {conn.name}")
            print(f"  ID:    {conn.id}")
            print(f"  State: {conn.state}")
            print()
        except Exception as exc:
            print(f"Connection '{conn_id}': not found or error — {exc}\n")


async def cmd_delete():
    """Delete both external connections (and all their items)."""
    client = get_client()
    for conn_id in CONNECTIONS:
        print(f"Deleting connection '{conn_id}'...")
        try:
            await (
                client.external
                .connections.by_external_connection_id(conn_id)
                .delete()
            )
            print(f"  ✓ Connection '{conn_id}' deleted.")
        except Exception as exc:
            print(f"  ✗ Could not delete '{conn_id}': {exc}")
    print("Done.")


# ── CLI ──────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="ServiceNow → Microsoft 365 External Connector Ingestion Tool",
    )
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("create", help="Create external connections in Microsoft Graph")
    sub.add_parser("schema", help="Register schemas on the connections")
    sub.add_parser("ingest", help="Ingest local JSON records as external items")
    sub.add_parser("status", help="Check connection state (Draft/Ready)")
    sub.add_parser("delete", help="Delete connections and all ingested items")

    args = parser.parse_args()

    dispatch = {
        "create": cmd_create,
        "schema": cmd_schema,
        "ingest": cmd_ingest,
        "status": cmd_status,
        "delete": cmd_delete,
    }

    asyncio.run(dispatch[args.command]())


if __name__ == "__main__":
    main()
