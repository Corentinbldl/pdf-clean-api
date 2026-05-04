from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import FileResponse
import tempfile
import os
from improve_pdf import improve_pdf

app = FastAPI()

@app.get("/")
def health():
    return {"status": "ok"}

@app.post("/clean-pdf")
async def clean_pdf(file: UploadFile = File(...), dpi: int = Form(300)):
    if file.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="Le fichier doit être un PDF")

    input_path = None
    output_path = None

    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as input_tmp:
            input_path = input_tmp.name
            input_tmp.write(await file.read())

        output_path = input_path.replace(".pdf", "_clean.pdf")

        improve_pdf(input_path, output_path, dpi=dpi)

        return FileResponse(
            output_path,
            media_type="application/pdf",
            filename="document_clean.pdf"
        )

    finally:
        if input_path and os.path.exists(input_path):
            os.remove(input_path)