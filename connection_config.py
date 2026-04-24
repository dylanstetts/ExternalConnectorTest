"""External connection definitions and schema configurations for Copilot grounding."""

from msgraph.generated.models.external_connectors.external_connection import ExternalConnection
from msgraph.generated.models.external_connectors.schema import Schema
from msgraph.generated.models.external_connectors.property_ import Property_
from msgraph.generated.models.external_connectors.property_type import PropertyType
from msgraph.generated.models.external_connectors.label import Label

# ---------------------------------------------------------------------------
# Business CIs connection
# ---------------------------------------------------------------------------
BUSINESS_CI_CONNECTION_ID = "servicenowBusinessCIs"

BUSINESS_CI_CONNECTION = ExternalConnection(
    id=BUSINESS_CI_CONNECTION_ID,
    name="ServiceNow Business CIs",
    description="Configuration items from the ServiceNow CMDB — servers, applications, databases, network devices, and storage systems.",
)

BUSINESS_CI_SCHEMA = Schema(
    base_type="microsoft.graph.externalItem",
    properties=[
        Property_(
            name="ciId",
            type=PropertyType.String,
            is_searchable=False,
            is_retrievable=True,
            is_queryable=True,
            labels=[],
        ),
        Property_(
            name="name",
            type=PropertyType.String,
            is_searchable=True,
            is_retrievable=True,
            is_queryable=True,
            labels=[Label.Title],
        ),
        Property_(
            name="ciClass",
            type=PropertyType.String,
            is_searchable=True,
            is_retrievable=True,
            is_queryable=True,
            is_refinable=True,
            labels=[],
        ),
        Property_(
            name="environment",
            type=PropertyType.String,
            is_searchable=False,
            is_retrievable=True,
            is_queryable=True,
            is_refinable=True,
            labels=[],
        ),
        Property_(
            name="status",
            type=PropertyType.String,
            is_searchable=False,
            is_retrievable=True,
            is_queryable=True,
            is_refinable=True,
            labels=[],
        ),
        Property_(
            name="assignedTo",
            type=PropertyType.String,
            is_searchable=True,
            is_retrievable=True,
            is_queryable=True,
            labels=[Label.LastModifiedBy],
        ),
        Property_(
            name="department",
            type=PropertyType.String,
            is_searchable=True,
            is_retrievable=True,
            is_queryable=True,
            is_refinable=True,
            labels=[],
        ),
        Property_(
            name="location",
            type=PropertyType.String,
            is_searchable=True,
            is_retrievable=True,
            labels=[],
        ),
        Property_(
            name="description",
            type=PropertyType.String,
            is_searchable=True,
            is_retrievable=True,
            labels=[],
        ),
        Property_(
            name="lastUpdated",
            type=PropertyType.DateTime,
            is_searchable=False,
            is_retrievable=True,
            is_queryable=True,
            is_refinable=True,
            labels=[Label.LastModifiedDateTime],
        ),
        Property_(
            name="url",
            type=PropertyType.String,
            is_searchable=False,
            is_retrievable=True,
            labels=[Label.Url],
        ),
    ],
)

# ---------------------------------------------------------------------------
# Requested Items connection
# ---------------------------------------------------------------------------
REQUESTED_ITEM_CONNECTION_ID = "servicenowRequestedItems"

REQUESTED_ITEM_CONNECTION = ExternalConnection(
    id=REQUESTED_ITEM_CONNECTION_ID,
    name="ServiceNow Requested Items",
    description="Service requests (RITMs) from ServiceNow — hardware, software, access, and general requests.",
)

REQUESTED_ITEM_SCHEMA = Schema(
    base_type="microsoft.graph.externalItem",
    properties=[
        Property_(
            name="ritmNumber",
            type=PropertyType.String,
            is_searchable=True,
            is_retrievable=True,
            is_queryable=True,
            labels=[],
        ),
        Property_(
            name="shortDescription",
            type=PropertyType.String,
            is_searchable=True,
            is_retrievable=True,
            is_queryable=True,
            labels=[Label.Title],
        ),
        Property_(
            name="requestNumber",
            type=PropertyType.String,
            is_searchable=False,
            is_retrievable=True,
            is_queryable=True,
            labels=[],
        ),
        Property_(
            name="requestedFor",
            type=PropertyType.String,
            is_searchable=True,
            is_retrievable=True,
            is_queryable=True,
            labels=[],
        ),
        Property_(
            name="openedBy",
            type=PropertyType.String,
            is_searchable=True,
            is_retrievable=True,
            labels=[Label.CreatedBy],
        ),
        Property_(
            name="priority",
            type=PropertyType.String,
            is_searchable=False,
            is_retrievable=True,
            is_queryable=True,
            is_refinable=True,
            labels=[],
        ),
        Property_(
            name="state",
            type=PropertyType.String,
            is_searchable=False,
            is_retrievable=True,
            is_queryable=True,
            is_refinable=True,
            labels=[],
        ),
        Property_(
            name="category",
            type=PropertyType.String,
            is_searchable=False,
            is_retrievable=True,
            is_queryable=True,
            is_refinable=True,
            labels=[],
        ),
        Property_(
            name="assignedTo",
            type=PropertyType.String,
            is_searchable=True,
            is_retrievable=True,
            is_queryable=True,
            labels=[],
        ),
        Property_(
            name="openedAt",
            type=PropertyType.DateTime,
            is_searchable=False,
            is_retrievable=True,
            is_queryable=True,
            is_refinable=True,
            labels=[Label.CreatedDateTime],
        ),
        Property_(
            name="closedAt",
            type=PropertyType.DateTime,
            is_searchable=False,
            is_retrievable=True,
            is_queryable=True,
            labels=[],
        ),
        Property_(
            name="description",
            type=PropertyType.String,
            is_searchable=True,
            is_retrievable=True,
            labels=[],
        ),
        Property_(
            name="url",
            type=PropertyType.String,
            is_searchable=False,
            is_retrievable=True,
            labels=[Label.Url],
        ),
    ],
)

# ---------------------------------------------------------------------------
# Convenience lookups
# ---------------------------------------------------------------------------
CONNECTIONS = {
    BUSINESS_CI_CONNECTION_ID: {
        "connection": BUSINESS_CI_CONNECTION,
        "schema": BUSINESS_CI_SCHEMA,
        "data_file": "data/business_cis.json",
    },
    REQUESTED_ITEM_CONNECTION_ID: {
        "connection": REQUESTED_ITEM_CONNECTION,
        "schema": REQUESTED_ITEM_SCHEMA,
        "data_file": "data/requested_items.json",
    },
}
