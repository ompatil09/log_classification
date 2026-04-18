from fastapi import FastAPI, UploadFile, HTTPException
from fastapi.responses import FileResponse
import pandas as pd
import os

app = FastAPI()

@app.get("/")
async def root():
    return {"message": "Test Server Running!", "endpoints": ["/test/", "/docs", "/redoc"]}

@app.get("/test/")
async def test_endpoint():
    return {"status": "Test endpoint working!"}

@app.post("/classify/")
async def classify_logs(file: UploadFile):
    try:
        # Simple test without importing classify module
        df = pd.read_csv(file.file)
        
        # Validate required columns
        if "source" not in df.columns or "log_message" not in df.columns:
            raise HTTPException(status_code=400, detail="CSV must contain 'source' and 'log_message' columns.")

        # Add dummy classification for testing
        df["target_label"] = "Test Classification"

        # Ensure output folder exists
        os.makedirs("resources", exist_ok=True)

        # Save output
        output_file = "resources/test_output.csv"
        df.to_csv(output_file, index=False)

        return FileResponse(output_file, media_type='text/csv', filename="test_classified_logs.csv")
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
    finally:
        file.file.close()
