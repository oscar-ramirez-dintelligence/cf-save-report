"""
Cliente de BigQuery para inserción de registros CFDI.

Principios del Zen de Python aplicados:
- Simple es mejor que complejo
- Flat is better than nested
- Errores nunca deben pasar silenciosamente
"""

import logging
import os
from typing import Any

from google.cloud import bigquery

logger = logging.getLogger(__name__)

# Configuración
PROJECT_ID = os.getenv("GCP_PROJECT", "dev-io-dintelligence-similares")
DATASET_ID = os.getenv("BQ_DATASET", "cfdi_reports")
TABLE_ID = os.getenv("BQ_TABLE", "facturas")

# Cliente BigQuery (reutilizable)
_client = None


def _get_client() -> bigquery.Client:
    """Obtiene o crea cliente de BigQuery."""
    global _client
    if _client is None:
        _client = bigquery.Client(project=PROJECT_ID)
    return _client


def insert_to_bigquery(record: dict[str, Any]) -> None:
    """
    Inserta un registro en BigQuery usando streaming insert.
    
    Args:
        record: Diccionario con datos a insertar
        
    Raises:
        Exception: Si la inserción falla
    """
    client = _get_client()
    table_ref = f"{PROJECT_ID}.{DATASET_ID}.{TABLE_ID}"
    
    # Streaming insert - simple y directo
    errors = client.insert_rows_json(table_ref, [record])
    
    if errors:
        error_msg = f"Error insertando en BigQuery: {errors}"
        logger.error(error_msg)
        raise Exception(error_msg)
    
    logger.info("Registro insertado exitosamente en %s", table_ref)


def insert_batch_to_bigquery(records: list[dict[str, Any]]) -> None:
    """
    Inserta múltiples registros en BigQuery.
    
    Args:
        records: Lista de diccionarios con datos a insertar
        
    Raises:
        Exception: Si la inserción falla
    """
    if not records:
        logger.warning("No hay registros para insertar")
        return
    
    client = _get_client()
    table_ref = f"{PROJECT_ID}.{DATASET_ID}.{TABLE_ID}"
    
    errors = client.insert_rows_json(table_ref, records)
    
    if errors:
        error_msg = f"Error insertando {len(records)} registros: {errors}"
        logger.error(error_msg)
        raise Exception(error_msg)
    
    logger.info("%d registros insertados en %s", len(records), table_ref)
