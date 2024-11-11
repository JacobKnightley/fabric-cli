from enum import Enum


class FabricItemType(Enum):
    DASHBOARD = "Dashboard"
    DATAMART = "Datamart"
    DATA_PIPELINE = "DataPipeline"
    ENVIRONMENT = "Environment"
    EVENTHOUSE = "Eventhouse"
    EVENTSTREAM = "Eventstream"
    KQL_DASHBOARD = "KQLDashboard"
    KQL_DATABASE = "KQLDatabase"
    KQL_QUERYSET = "KQLQueryset"
    LAKEHOUSE = "Lakehouse"
    MIRRORED_WAREHOUSE = (
        "MirroredDatabase"  # MirroredWarehouse > seems a bug in the API docs
    )
    ML_EXPERIMENT = "MLExperiment"
    ML_MODEL = "MLModel"
    NOTEBOOK = "Notebook"
    PAGINATED_REPORT = "PaginatedReport"
    REPORT = "Report"
    SEMANTIC_MODEL = "SemanticModel"
    SPARK_JOB_DEFINITION = "SparkJobDefinition"
    SQL_ENDPOINT = "SQLEndpoint"
    WAREHOUSE = "Warehouse"

    @classmethod
    def from_string(cls, item_type_str):
        """Case-insensitive match for enum values."""
        for item in cls:
            if item.value.lower() == item_type_str.lower():
                return item.value
        raise ValueError(f"{item_type_str} is not a valid FabricItemType.")


class LakehouseFolders(Enum):
    FILES = "Files"
    TABLES = "Tables"
    TABLE_MAINTENANCE = "TableMaintenance"


class WarehouseFolders(Enum):
    FILES = "Files"
    TABLES = "Tables"


class SemanticModelFolders(Enum):
    TABLES = "Tables"


class SparkJobDefinitionFolders(Enum):
    LIBS = "Libs"
    MAIN = "Main"
    SNAPSHOTS = "Snapshots"


class KQLDatabaseFolders(Enum):
    TABLES = "Tables"
    SHORTCUT = "Shorcut"


# TODO validate MirroredWarehouse OneLake folders
class MirroredWarehouseFolders(Enum):
    FILES = "Files"
    TABLES = "Tables"

format_mapping = {
    FabricItemType.DASHBOARD: "dashboards",
    FabricItemType.DATA_PIPELINE: "dataPipelines",
    FabricItemType.DATAMART: "datamarts",
    FabricItemType.ENVIRONMENT: "environments",
    FabricItemType.EVENTHOUSE: "eventhouses",
    FabricItemType.EVENTSTREAM: "eventstreams",
    FabricItemType.KQL_DASHBOARD: "kqlDashboards",
    FabricItemType.KQL_DATABASE: "kqlDatabases",
    FabricItemType.KQL_QUERYSET: "kqlQuerysets",
    FabricItemType.LAKEHOUSE: "lakehouses",
    FabricItemType.ML_EXPERIMENT: "mlExperiments",
    FabricItemType.ML_MODEL: "mlModels",
    FabricItemType.MIRRORED_WAREHOUSE: "mirroredWarehouses",
    FabricItemType.NOTEBOOK: "notebooks",
    FabricItemType.PAGINATED_REPORT: "paginatedReports",
    FabricItemType.REPORT: "reports",
    FabricItemType.SQL_ENDPOINT: "sqlEndpoints",
    FabricItemType.SEMANTIC_MODEL: "semanticModels",
    FabricItemType.SPARK_JOB_DEFINITION: "sparkJobDefinitions",
    FabricItemType.WAREHOUSE: "warehouses",
}
