# Indexing and Searching

## Index Documents

### Option A: Single Document

```json
POST /my-hebrew-index/_doc?pipeline=hebrew_analysis_pipeline
{
  "content": "הילדים אכלו גלידה בגינה"
}
```

### Option B: Reindex Existing Data

```json
POST _reindex
{
  "source": {
    "index": "my-old-index"
  },
  "dest": {
    "index": "my-hebrew-index",
    "pipeline": "hebrew_analysis_pipeline"
  }
}
```

### Option C: Set Pipeline as Default

```json
PUT /my-hebrew-index/_settings
{
  "index.default_pipeline": "hebrew_analysis_pipeline"
}
```

Then index normally:

```json
POST /my-hebrew-index/_doc
{
  "content": "הילדים אכלו גלידה בגינה"
}
```

## Search

Search is a two-step process:

### Step 1: Analyze the Query

```json
POST _inference/completion/hebrew-analyzer
{
  "input": "ילד"
}
```

### Step 2: Search with the Analyzed Query

```json
GET /my-hebrew-index/_search
{
  "query": {
    "match": {
      "content_analyzed": "ילד"
    }
  }
}
```

In production, wrap these two calls in your application code.
