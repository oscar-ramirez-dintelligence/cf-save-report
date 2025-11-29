"""
Script para crear la tabla de facturas CFDI en BigQuery.

Ejecutar antes del primer despliegue de la Cloud Function:
    python scripts/create_table.py
"""

import os
from google.cloud import bigquery


# Configuración
PROJECT_ID = os.getenv("GCP_PROJECT", "dev-io-dintelligence-similares")
DATASET_ID = os.getenv("BQ_DATASET", "cfdi_reports")
TABLE_ID = os.getenv("BQ_TABLE", "facturas")


def create_dataset_if_not_exists(client: bigquery.Client) -> None:
    """Crea el dataset si no existe."""
    dataset_ref = f"{PROJECT_ID}.{DATASET_ID}"
    
    try:
        client.get_dataset(dataset_ref)
        print(f"✓ Dataset {dataset_ref} ya existe")
    except Exception:
        dataset = bigquery.Dataset(dataset_ref)
        dataset.location = "US"
        dataset.description = "CFDI Reports - Facturas y documentos fiscales"
        client.create_dataset(dataset)
        print(f"✓ Dataset {dataset_ref} creado")


def create_table(client: bigquery.Client) -> None:
    """Crea la tabla de facturas."""
    table_ref = f"{PROJECT_ID}.{DATASET_ID}.{TABLE_ID}"
    
    # Schema basado en campos específicos de CFDI y metadata
    schema = [
        # Campos CFDI
        bigquery.SchemaField("rfc_emisor", "STRING", mode="NULLABLE"),
        bigquery.SchemaField("serie", "STRING", mode="NULLABLE"),
        bigquery.SchemaField("folio", "STRING", mode="NULLABLE"),
        bigquery.SchemaField("folio_fiscal", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("rfc_receptor", "STRING", mode="NULLABLE"),
        bigquery.SchemaField("rs_receptor", "STRING", mode="NULLABLE"),
        bigquery.SchemaField("fecha_factura", "TIMESTAMP", mode="NULLABLE"),
        bigquery.SchemaField("fecha_timbrado", "TIMESTAMP", mode="NULLABLE"),
        bigquery.SchemaField("forma_pago", "STRING", mode="NULLABLE"),
        bigquery.SchemaField("metodo_pago", "STRING", mode="NULLABLE"),
        bigquery.SchemaField("moneda", "STRING", mode="NULLABLE"),
        bigquery.SchemaField("tipo_cambio", "FLOAT64", mode="NULLABLE"),
        bigquery.SchemaField("iva", "FLOAT64", mode="NULLABLE"),
        bigquery.SchemaField("total", "FLOAT64", mode="NULLABLE"),
        bigquery.SchemaField("sub_total", "FLOAT64", mode="NULLABLE"),
        bigquery.SchemaField("total_descuento", "FLOAT64", mode="NULLABLE"),
        
        # Campos de metadata
        bigquery.SchemaField("gran_total", "FLOAT64", mode="NULLABLE"),
        bigquery.SchemaField("sucursal_nombre", "STRING", mode="NULLABLE"),
        bigquery.SchemaField("centro_consumo_nombre", "STRING", mode="NULLABLE"),
        bigquery.SchemaField("tipo_factura", "STRING", mode="NULLABLE"),
        bigquery.SchemaField("estatus", "STRING", mode="NULLABLE"),
        bigquery.SchemaField("estatus_solicitud_cancelacion", "STRING", mode="NULLABLE"),
        bigquery.SchemaField("total_cnf", "FLOAT64", mode="NULLABLE"),
        
        # Auditoría
        bigquery.SchemaField("created_at", "TIMESTAMP", mode="NULLABLE", 
                           default_value_expression="CURRENT_TIMESTAMP()"),
    ]
    
    table = bigquery.Table(table_ref, schema=schema)
    
    # Configuración de la tabla
    table.description = "Tabla de facturas CFDI procesadas desde Pub/Sub"
    table.time_partitioning = bigquery.TimePartitioning(
        type_=bigquery.TimePartitioningType.DAY,
        field="fecha_factura"
    )
    table.clustering_fields = ["centro_consumo_nombre"]
    
    # Crear tabla
    try:
        table = client.create_table(table)
        print(f"✓ Tabla {table_ref} creada exitosamente")
        print(f"  - Particionada por: fecha_factura (día)")
        print(f"  - Clustering: centro_consumo_nombre")
        print(f"  - Campos CFDI: 16")
        print(f"  - Campos Metadata: 7")
        print(f"  - Total campos: {len(schema)}")
    except Exception as e:
        if "Already Exists" in str(e):
            print(f"✓ Tabla {table_ref} ya existe")
        else:
            raise


def main():
    """Ejecuta la creación del dataset y tabla."""
    print("=" * 60)
    print("Creación de tabla BigQuery para CFDI Reports")
    print("=" * 60)
    print(f"Proyecto: {PROJECT_ID}")
    print(f"Dataset: {DATASET_ID}")
    print(f"Tabla: {TABLE_ID}")
    print()
    
    client = bigquery.Client(project=PROJECT_ID)
    
    create_dataset_if_not_exists(client)
    create_table(client)
    
    print()
    print("=" * 60)
    print("✓ Proceso completado")
    print("=" * 60)


if __name__ == "__main__":
    main()
