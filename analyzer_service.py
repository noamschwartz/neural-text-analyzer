from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Union
from transformers import AutoTokenizer, AutoModel, AutoModelForSeq2SeqLM
from contextlib import asynccontextmanager
import torch

# Global models (loaded once at startup)
he_model = None
he_tokenizer = None
de_model = None
de_tokenizer = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load models at startup."""
    global he_model, he_tokenizer, de_model, de_tokenizer

    print("Loading Hebrew model (DictaBERT-Lex)...")
    he_tokenizer = AutoTokenizer.from_pretrained("dicta-il/dictabert-lex")
    he_model = AutoModel.from_pretrained("dicta-il/dictabert-lex", trust_remote_code=True)
    he_model.eval()

    print("Loading German model (CompoundPiece)...")
    de_tokenizer = AutoTokenizer.from_pretrained("benjamin/compoundpiece")
    de_model = AutoModelForSeq2SeqLM.from_pretrained("benjamin/compoundpiece")

    if torch.cuda.is_available():
        he_model.to("cuda")
        de_model.to("cuda")

    print("Models loaded successfully!")
    yield
    print("Shutting down...")

app = FastAPI(
    title="Neural Text Analyzer",
    description="Multi-language text normalization service",
    version="1.0.0",
    lifespan=lifespan
)

class InferenceRequest(BaseModel):
    """ES Inference API sends: {"input": ["text1", "text2"]} or {"input": "text"}"""
    input: Union[str, List[str]]

def format_response(normalized_text: str) -> dict:
    """
    Normalize output to OpenAI-compatible format for ES Inference API.
    ES extracts: $.choices[*].message.content
    You do not need to stick with the OpenAI output format.
    Using it here for consistency reasons, since using the completions API.
    """
    return {
        "choices": [
            {"message": {"content": normalized_text}}
        ]
    }

@app.post("/analyze/hebrew")
async def analyze_hebrew(request: InferenceRequest):
    """Hebrew lemmatization using DictaBERT-Lex."""
    global he_model, he_tokenizer

    if he_model is None:
        raise HTTPException(status_code=503, detail="Model not loaded")

    # Handle input (can be string or list)
    if isinstance(request.input, str):
        texts = [request.input]
    else:
        texts = request.input

    # Run prediction
    with torch.no_grad():
        results = he_model.predict(texts, he_tokenizer)

    # results format: [[[word, lemma], [word, lemma], ...]]
    if results and results[0]:
        lemmas = []
        for word, lemma in results[0]:
            if lemma == '[BLANK]':
                lemma = word
            lemmas.append(lemma)
        normalized = " ".join(lemmas)
    else:
        normalized = ""

    return format_response(normalized)

@app.post("/analyze/german")
async def analyze_german(request: InferenceRequest):
    """German decompounding using CompoundPiece (supports 56 languages)."""
    global de_model, de_tokenizer

    if de_model is None:
        raise HTTPException(status_code=503, detail="Model not loaded")

    # Handle input
    if isinstance(request.input, str):
        text = request.input
    else:
        text = request.input[0] if request.input else ""

    # Format: "de: <word>" for German
    input_text = f"de: {text}"

    inputs = de_tokenizer(input_text, return_tensors="pt")
    if torch.cuda.is_available():
        inputs = {k: v.to("cuda") for k, v in inputs.items()}

    with torch.no_grad():
        outputs = de_model.generate(**inputs, max_length=128)

    # IMPORTANT: decode outputs[0], not outputs
    result = de_tokenizer.decode(outputs[0], skip_special_tokens=True)

    # Clean up: "de: Donau-Dampf-Schiff" -> "Donau Dampf Schiff"
    if result.startswith("de: "):
        clean_result = result[4:].replace("-", " ")
    elif result.startswith("de:-"):
        clean_result = result[4:].replace("-", " ")
    elif result.startswith("de:"):
        clean_result = result[3:].replace("-", " ")
    else:
        clean_result = result.replace("-", " ")

    return format_response(clean_result.strip())

@app.get("/health")
async def health():
    return {"status": "healthy"}
