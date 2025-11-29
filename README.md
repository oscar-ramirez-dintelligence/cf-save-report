# CF Save Report - Cloud Function para CFDI a BigQuery

Cloud Function de GCP que procesa mensajes de Pub/Sub con XMLs CFDI codificados en base64 y los inserta en BigQuery usando streaming.

## Estructura del Proyecto

```
cf-save-report/
├── function/                    # Código de la Cloud Function
│   ├── main.py                 # Entry point de la función
│   ├── cfdi_parser.py          # Parser de XML CFDI
│   ├── bigquery_client.py      # Cliente de BigQuery
│   └── requirements.txt
├── scripts/                     # Scripts de utilidad
│   ├── create_table.py         # Crear tabla en BigQuery
│   ├── test_publish.py         # Publicar mensaje de prueba
│   ├── setup_cloudbuild_permissions.sh
│   └── requirements.txt
├── config/                      # Configuraciones
│   └── settings.py
├── cloudbuild.yaml             # CI/CD con Cloud Build
├── deploy.sh                   # Script de despliegue manual
├── CICD.md                     # Documentación CI/CD
└── README.md
```

## Pub/Sub Topic

- **Topic**: `projects/dev-io-dintelligence-similares/topics/save-report`

## Formato del Mensaje

```json
{
  "xml": "PD94bWwgdmVyc2lvbj0iMS4wIiBlbmNvZGluZz0iVVRGLTgiPz4...",
  "metadata": {
    "key1": "value1",
    "key2": "value2"
  }
}
```

## Setup Inicial

### 1. Crear tabla en BigQuery

```bash
python scripts/create_table.py
```

### 2. Configurar permisos de Cloud Build

```bash
chmod +x scripts/setup_cloudbuild_permissions.sh
./scripts/setup_cloudbuild_permissions.sh
```

### 3. Configurar CI/CD

Ver instrucciones detalladas en [CICD.md](CICD.md)

## Despliegue

### Automático (Recomendado)
Push a la rama `main` despliega automáticamente via Cloud Build.

### Manual
```bash
# Con Cloud Build
gcloud builds submit --config=cloudbuild.yaml

# O con script local
./deploy.sh
```
