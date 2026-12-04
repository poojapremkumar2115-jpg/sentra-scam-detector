import time
from fastapi import APIRouter, File, HTTPException, UploadFile
from pydantic import BaseModel
from backend.services.ocr import extract_text_from_image
from backend.services.predictor import predict_message
from backend.explainer import analyze_explanations

router = APIRouter(tags=["Analyze"])

class TextRequest(BaseModel):
    message: str

@router.post("/predict-text")
def analyze_text(req: TextRequest):
    if not req.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty.")
    start = time.perf_counter()
    result = predict_message(req.message)
    explanations = analyze_explanations(req.message)
    elapsed_ms = round((time.perf_counter() - start) * 1000, 1)
    return {
        "input_type": "text",
        "extracted_text": req.message,
        "latency_ms": elapsed_ms,
        **result,
        **explanations,
    }

@router.post("/predict-image")
async def analyze_image(file: UploadFile = File(...)):
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Please upload a valid image (PNG/JPG).")
    start = time.perf_counter()
    image_bytes = await file.read()
    extracted_text = extract_text_from_image(image_bytes)
    if not extracted_text:
        raise HTTPException(status_code=422, detail="No readable text found in the screenshot.")
    result = predict_message(extracted_text)
    explanations = analyze_explanations(extracted_text)
    elapsed_ms = round((time.perf_counter() - start) * 1000, 1)
    return {
        "input_type": "ocr",
        "extracted_text": extracted_text,
        "latency_ms": elapsed_ms,
        **result,
        **explanations,
    }