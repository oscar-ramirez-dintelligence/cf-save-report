"""
Cloud Function para procesar CFDIs desde Pub/Sub e insertarlos en BigQuery.

Siguiendo el Zen de Python:
- Simple es mejor que complejo
- Explícito es mejor que implícito
- Legibilidad cuenta
"""

import base64
import json
import logging
from typing import Any

import functions_framework
from cloudevents.http import CloudEvent

from cfdi_parser import parse_cfdi_xml
from bigquery_client import insert_to_bigquery

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@functions_framework.cloud_event
def process_cfdi(cloud_event: CloudEvent) -> None:
    """
    Procesa mensaje de Pub/Sub con CFDI y lo inserta en BigQuery.
    
    Args:
        cloud_event: Evento de Pub/Sub con datos del CFDI
    """
    try:
        # Decodificar mensaje de Pub/Sub
        pubsub_data = base64.b64decode(cloud_event.data["message"]["data"])
        message = json.loads(pubsub_data)
        
        # Validar estructura del mensaje
        if "xml" not in message:
            raise ValueError("Mensaje sin campo 'xml'")
        
        # Decodificar XML de base64
        xml_content = base64.b64decode(message["xml"])
        metadata = message.get("metadata", {})
        
        logger.info("Procesando CFDI con metadata: %s", metadata)
        
        # Parsear CFDI
        cfdi_data = parse_cfdi_xml(xml_content)
        
        # Combinar datos del CFDI con metadata (metadata tiene prioridad)
        record = {**cfdi_data, **metadata}
        
        # Insertar en BigQuery
        insert_to_bigquery(record)
        
        logger.info("CFDI procesado exitosamente: %s", cfdi_data.get("folio_fiscal"))
        
    except Exception as e:
        logger.error("Error procesando CFDI: %s", str(e), exc_info=True)
        raise
