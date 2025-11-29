"""
Parser de XML CFDI versión 4.0.

Principios aplicados del Zen de Python:
- Explícito es mejor que implícito
- Simple es mejor que complejo
- Los errores nunca deben pasar silenciosamente
"""

from datetime import datetime
from typing import Any
from xml.etree import ElementTree as ET


# Namespaces CFDI 4.0
NAMESPACES = {
    'cfdi': 'http://www.sat.gob.mx/cfd/4',
    'tfd': 'http://www.sat.gob.mx/TimbreFiscalDigital',
}


def parse_cfdi_xml(xml_content: bytes) -> dict[str, Any]:
    """
    Parsea XML CFDI y extrae información relevante.
    
    Args:
        xml_content: Contenido XML en bytes
        
    Returns:
        Diccionario con datos extraídos del CFDI
    """
    root = ET.fromstring(xml_content)
    
    # Datos del comprobante
    comprobante = _extract_comprobante(root)
    
    # Datos del emisor
    emisor = _extract_emisor(root)
    
    # Datos del receptor
    receptor = _extract_receptor(root)
    
    # Timbre fiscal digital
    timbre = _extract_timbre(root)
    
    # IVA
    iva = _extract_iva(root)
    
    return {
        **comprobante,
        **emisor,
        **receptor,
        **timbre,
        **iva,
    }


def _extract_comprobante(root: ET.Element) -> dict[str, Any]:
    """Extrae atributos del Comprobante."""
    return {
        'serie': root.get('Serie'),
        'folio': root.get('Folio'),
        'fecha_factura': root.get('Fecha'),
        'forma_pago': root.get('FormaPago'),
        'metodo_pago': root.get('MetodoPago'),
        'moneda': root.get('Moneda'),
        'tipo_cambio': _to_float(root.get('TipoCambio')),
        'sub_total': _to_float(root.get('Subtotal')),
        'total': _to_float(root.get('Total')),
        'total_descuento': _to_float(root.get('Descuento')),
    }


def _extract_emisor(root: ET.Element) -> dict[str, Any]:
    """Extrae datos del Emisor."""
    emisor = root.find('cfdi:Emisor', NAMESPACES)
    if emisor is None:
        return {}
    
    return {
        'rfc_emisor': emisor.get('Rfc'),
    }


def _extract_receptor(root: ET.Element) -> dict[str, Any]:
    """Extrae datos del Receptor."""
    receptor = root.find('cfdi:Receptor', NAMESPACES)
    if receptor is None:
        return {}
    
    return {
        'rfc_receptor': receptor.get('Rfc'),
        'rs_receptor': receptor.get('Nombre'),
    }


def _extract_timbre(root: ET.Element) -> dict[str, Any]:
    """Extrae datos del Timbre Fiscal Digital."""
    complemento = root.find('cfdi:Complemento', NAMESPACES)
    if complemento is None:
        return {}
    
    timbre = complemento.find('tfd:TimbreFiscalDigital', NAMESPACES)
    if timbre is None:
        return {}
    
    return {
        'folio_fiscal': timbre.get('UUID'),
        'fecha_timbrado': timbre.get('FechaTimbrado'),
    }


def _extract_iva(root: ET.Element) -> dict[str, Any]:
    """Extrae IVA del comprobante."""
    impuestos = root.find('cfdi:Impuestos', NAMESPACES)
    if impuestos is None:
        return {'iva': None}
    
    total_traslados = impuestos.get('TotalImpuestosTrasladados')
    return {
        'iva': _to_float(total_traslados),
    }


def _to_float(value: str | None) -> float | None:
    """Convierte string a float, retorna None si no es posible."""
    if value is None:
        return None
    try:
        return float(value)
    except (ValueError, TypeError):
        return None
