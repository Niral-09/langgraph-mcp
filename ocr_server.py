from fastapi import FastAPI, UploadFile, File
from paddleocr import PaddleOCR
import uvicorn

app = FastAPI()
ocr = PaddleOCR(use_angle_cls=True, lang='en')

@app.post("/ocr")
async def run_ocr(file: UploadFile = File(...)):
    with open("temp.pdf", "wb") as f:
        f.write(await file.read())
    result = ocr.ocr("temp.pdf")
    text = "\n".join([line[1][0] for line in result[0]])
    return {"text": text}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
