"""
Ejemplo de cómo publicar un mensaje al topic de Pub/Sub para testing.

Uso:
    python scripts/test_publish.py
"""

import base64
import json
import os
from google.cloud import pubsub_v1


PROJECT_ID = os.getenv("GCP_PROJECT", "dev-io-dintelligence-similares")
TOPIC_ID = "save-report"


def publish_test_message():
    """Publica un mensaje de prueba al topic."""
    
    # XML CFDI de ejemplo (simplificado)
    xml_example = """<?xml version="1.0" encoding="UTF-8"?>
<cfdi:Comprobante xmlns:cfdi="http://www.sat.gob.mx/cfd/4" 
    xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
    Version="4.0" 
    Serie="A" 
    Folio="12345"
    Fecha="2025-11-29T10:30:00"
    FormaPago="03"
    MetodoPago="PUE"
    Moneda="MXN"
    Subtotal="1000.00"
    Total="1160.00">
    
    <cfdi:Emisor Rfc="XAXX010101000" Nombre="Empresa Ejemplo SA"/>
    
    <cfdi:Receptor Rfc="XAXX010101001" Nombre="Cliente Ejemplo SA de CV"/>
    
    <cfdi:Conceptos>
        <cfdi:Concepto ClaveProdServ="01010101" Cantidad="1" ClaveUnidad="E48"
            Descripcion="Servicio de ejemplo" ValorUnitario="1000.00" Importe="1000.00"/>
    </cfdi:Conceptos>
    
    <cfdi:Impuestos TotalImpuestosTrasladados="160.00">
        <cfdi:Traslados>
            <cfdi:Traslado Base="1000.00" Impuesto="002" TipoFactor="Tasa" 
                TasaOCuota="0.160000" Importe="160.00"/>
        </cfdi:Traslados>
    </cfdi:Impuestos>
    
    <cfdi:Complemento>
        <tfd:TimbreFiscalDigital xmlns:tfd="http://www.sat.gob.mx/TimbreFiscalDigital"
            Version="1.1"
            UUID="12345678-1234-1234-1234-123456789012"
            FechaTimbrado="2025-11-29T10:31:00"
            SelloSAT="sello_ejemplo"
            NoCertificadoSAT="00001000000123456789"
            RfcProvCertif="SAT970701NN3"/>
    </cfdi:Complemento>
</cfdi:Comprobante>"""
    
    # Codificar XML en base64
    xml_b64 = base64.b64encode(xml_example.encode()).decode()
    
    # Mensaje completo con metadata
    message = {
        "xml": xml_b64,
        "metadata": {
            "gran_total": 1160.00,
            "sucursal_nombre": "Sucursal Centro",
            "centro_consumo_nombre": "CC-001",
            "tipo_factura": "NORMAL",
            "estatus": "ACTIVO",
            "estatus_solicitud_cancelacion": "N/A",
            "total_cnf": 1160.00
        }
    }
    
    # Publicar mensaje
    publisher = pubsub_v1.PublisherClient()
    topic_path = publisher.topic_path(PROJECT_ID, TOPIC_ID)
    
    message_json = json.dumps(message).encode()
    future = publisher.publish(topic_path, message_json)
    
    message_id = future.result()
    
    print(f"✓ Mensaje publicado exitosamente")
    print(f"  Message ID: {message_id}")
    print(f"  Topic: {topic_path}")
    print(f"  Folio Fiscal: 12345678-1234-1234-1234-123456789012")
    print(f"  Centro Consumo: CC-001")


if __name__ == "__main__":
    publish_test_message()
