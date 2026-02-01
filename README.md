# Neural Text Analyzer for Elasticsearch

A FastAPI service that provides neural text analysis for morphologically complex languages using the Elasticsearch Inference API.

**Supported Languages:**
- **Hebrew** - Lemmatization using [DictaBERT-Lex](https://huggingface.co/dicta-il/dictabert-lex)
- **German** - Decompounding using [CompoundPiece](https://huggingface.co/benjamin/compoundpiece) (supports 56 languages)

## Prerequisites

- Python 3.10+
- Elasticsearch 8.x (self-managed, Elastic Cloud, or Serverless)
- [ngrok](https://ngrok.com/) (for testing)

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the Service

```bash
python -m uvicorn analyzer_service:app --port 8000
```

Wait for "Models loaded successfully!" (~30-60 seconds on first run as models download).

### 3. Test Locally

```bash
# Hebrew
curl -X POST http://localhost:8000/analyze/hebrew \
  -H "Content-Type: application/json" \
  -d '{"input": "הילדים אכלו גלידה בגינה"}'

# German
curl -X POST http://localhost:8000/analyze/german \
  -H "Content-Type: application/json" \
  -d '{"input": "Donaudampfschifffahrt"}'
```

### 4. Expose for Elasticsearch

For any Elasticsearch deployment (including Elastic Cloud and Serverless), expose your local service using ngrok:

```bash
ngrok http 8000
```

Use the generated HTTPS URL in your Elasticsearch inference endpoint configuration.

## Elasticsearch Configuration

See the `elasticsearch/` folder for configuration files:

1. `1_inference_endpoint_ngrok.json` - Testing configuration with ngrok
2. `2_inference_endpoint_production.json` - Production configuration with API Gateway
3. `3_ingest_pipeline.json` - Ingest pipeline configuration
4. `4_index_mapping.json` - Index mapping with whitespace analyzer
5. `5_index_and_search.md` - Document indexing and search examples

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/analyze/hebrew` | POST | Hebrew lemmatization |
| `/analyze/german` | POST | German decompounding |
| `/health` | GET | Health check |

### Request Format

```json
{
  "input": "your text here"
}
```

### Response Format

```json
{
  "choices": [
    {"message": {"content": "analyzed text here"}}
  ]
}
```

## Production Deployment

For production, deploy the service to a persistent infrastructure:
- AWS API Gateway + Lambda
- AWS EC2 / ECS
- Google Cloud Run
- Any container service

Use `secret_parameters` in your ES inference endpoint to securely store API keys.

## References

- [Elasticsearch Custom Inference API](https://www.elastic.co/docs/api/doc/elasticsearch/operation/operation-inference-put-custom)
- [DictaBERT-Lex](https://huggingface.co/dicta-il/dictabert-lex)
- [CompoundPiece](https://huggingface.co/benjamin/compoundpiece)
- [DictaBERT Paper](https://arxiv.org/pdf/2305.14214)
