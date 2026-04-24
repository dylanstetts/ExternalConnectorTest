# ServiceNow External Connector for Microsoft 365 Copilot

A Python ingestion tool that reads ServiceNow-like records from local JSON files
and publishes them into Microsoft 365 as external items using the Microsoft Graph
External Connectors API. Once ingested, the data becomes searchable in Microsoft
Search and available as grounded knowledge for Microsoft 365 Copilot -- with no
runtime connection to the source system.

## What it does

This tool creates two Microsoft Graph external connections that model common
ServiceNow custom tables:

| Connection | Description | Records |
|---|---|---|
| `servicenowBusinessCIs` | CMDB Configuration Items -- servers, applications, databases, network devices, storage | 25 |
| `servicenowRequestedItems` | Service Requests (RITMs) -- hardware, software, access, and general requests | 25 |

Each connection has a Copilot-optimized schema with semantic labels (`title`,
`url`, `createdBy`, `createdDateTime`, `lastModifiedBy`, `lastModifiedDateTime`)
and refinable facets for filtering in Microsoft Search.

Every external item includes:

- **Structured properties** conforming to the registered schema
- **Full-text content block** combining key fields for semantic search
- **Synthetic ServiceNow URL** (e.g., `contoso.service-now.com/nav_to.do?uri=...`)
- **Tenant-wide ACL** (`Everyone` grant) for demo simplicity

## Project structure

```
.
├── ingest.py              # CLI entry point (create / schema / ingest / status / delete)
├── graph_client.py        # CertificateCredential -> GraphServiceClient factory
├── connection_config.py   # Connection IDs, schema definitions, semantic labels
├── settings.py            # Loads config from environment variables or defaults
├── requirements.txt       # msgraph-sdk, azure-identity, cryptography
└── data/
    ├── business_cis.json        # 25 sample CMDB Configuration Items
    └── requested_items.json     # 25 sample Requested Items (RITMs)
```

## Prerequisites

- Python 3.9 or later
- A Microsoft 365 tenant with admin access
- An Entra ID (Azure AD) app registration with a certificate credential

### App registration

1. Go to the [Entra admin center](https://entra.microsoft.com/) and create a
   new app registration (single tenant, no redirect URI).
2. Under **Certificates & secrets**, upload a certificate (`.cer` or `.pem`
   public key). Keep the corresponding `.pfx` private key file locally.
3. Under **API permissions**, add the following **Application** permissions for
   Microsoft Graph:
   - `ExternalConnection.ReadWrite.OwnedBy`
   - `ExternalItem.ReadWrite.OwnedBy`
4. Click **Grant admin consent** for your tenant.
5. Note the **Application (client) ID** and **Directory (tenant) ID**.

## Setup

```bash
# Clone the repo
git clone https://github.com/dylanstetts/ExternalConnectorTest.git
cd ExternalConnectorTest

# Install dependencies
pip install -r requirements.txt

# Place your PFX certificate in the project root
cp /path/to/your/certificate.pfx ./repro.pfx
```

Configure credentials via environment variables or by editing `settings.py`:

```bash
export CLIENT_ID="your-client-id"
export TENANT_ID="your-tenant-id"
export CERTIFICATE_PATH="./repro.pfx"
export CERTIFICATE_PASSWORD=""   # leave empty if the PFX has no password
```

## Usage

Run the commands in order. Each step depends on the previous one.

### 1. Create connections

```bash
python3 ingest.py create
```

Creates both external connections in Microsoft Graph.

### 2. Register schemas

```bash
python3 ingest.py schema
```

Submits the schema definitions. Schema provisioning is asynchronous on the
Microsoft side and typically takes 1-5 minutes.

### 3. Wait for Ready state

```bash
python3 ingest.py status
```

Poll until both connections show `State: ready`. Items cannot be ingested until
the schema is provisioned.

### 4. Ingest items

```bash
python3 ingest.py ingest
```

Reads the JSON files from `data/` and pushes all 50 records as external items.
Includes retry logic for HTTP 429 (throttling) responses.

### 5. Verify

- **M365 Admin Center**: Settings > Search & intelligence > Data Sources --
  both connections should appear with item counts.
- **Microsoft Search**: Search for a CI name (e.g., "SAP ERP Production Server")
  or RITM number (e.g., "RITM0020019") in SharePoint or Office.com.
- **Microsoft 365 Copilot**: Ask questions like "What ServiceNow Business CIs
  are in the Production environment?" or "Show me open critical requested items."

### 6. Cleanup

```bash
python3 ingest.py delete
```

Deletes both connections and all ingested items.

## Schema details

### Business CIs

| Property | Type | Searchable | Refinable | Semantic Label |
|---|---|---|---|---|
| `ciId` | String | | | |
| `name` | String | Yes | | `title` |
| `ciClass` | String | Yes | Yes | |
| `environment` | String | | Yes | |
| `status` | String | | Yes | |
| `assignedTo` | String | Yes | | `lastModifiedBy` |
| `department` | String | Yes | Yes | |
| `location` | String | Yes | | |
| `description` | String | Yes | | |
| `lastUpdated` | DateTime | | Yes | `lastModifiedDateTime` |
| `url` | String | | | `url` |

### Requested Items

| Property | Type | Searchable | Refinable | Semantic Label |
|---|---|---|---|---|
| `ritmNumber` | String | Yes | | |
| `shortDescription` | String | Yes | | `title` |
| `requestNumber` | String | | | |
| `requestedFor` | String | Yes | | |
| `openedBy` | String | Yes | | `createdBy` |
| `priority` | String | | Yes | |
| `state` | String | | Yes | |
| `category` | String | | Yes | |
| `assignedTo` | String | Yes | | |
| `openedAt` | DateTime | | Yes | `createdDateTime` |
| `closedAt` | DateTime | | | |
| `description` | String | Yes | | |
| `url` | String | | | `url` |

## How Copilot grounding works

When items are ingested through the External Connectors API:

1. Microsoft 365 indexes the `content` text block and all `searchable`
   properties for full-text and semantic search.
2. Semantic labels (e.g., `title`, `url`, `createdBy`) tell Copilot how to
   interpret and present each property in natural language responses.
3. Refinable properties enable faceted filtering in Microsoft Search result
   pages.
4. At query time, Copilot retrieves relevant external items based on semantic
   similarity to the user's prompt -- without contacting the original data
   source.

The source system (ServiceNow) is only needed during ingestion. After that,
Microsoft 365 owns the indexed copy and serves it independently.

## Notes

- The sample data is fictional and uses a synthetic ServiceNow base URL
  (`contoso.service-now.com`). No live ServiceNow instance is required.
- ACLs are set to `Everyone` for demonstration purposes. In production, map
  ServiceNow groups to Entra ID groups or users.
- The tool performs a full crawl on each run. For production use, implement
  incremental ingestion based on `sys_updated_on` timestamps.
- Certificate files (`.pfx`, `.pem`, `.key`) are excluded from version control
  via `.gitignore`.

## License

MIT
