from fastapi import APIRouter, UploadFile, File, HTTPException, WebSocket, Body
from fastapi.responses import Response
from .ingestion import process_upload, get_job_result, ingest_realtime_log, realtime_logs, get_stats
import asyncio
import io

router = APIRouter()

@router.post("/logs/upload")
async def upload_logs(file: UploadFile = File(...)):
    if not (file.filename.endswith('.csv') or file.filename.endswith('.xlsx')):
         raise HTTPException(status_code=400, detail="Invalid file type")
         
    try:
        content = await file.read()
        job_id, count = process_upload(content, file.filename)
        return {"jobId": job_id, "processed_count": count}
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/logs/download/{jobId}")
async def download_classified_logs(jobId: str):
    df = get_job_result(jobId)
    if df is None:
        raise HTTPException(status_code=404, detail="Job ID not found")
    
    # Export to CSV
    stream = io.StringIO()
    df.to_csv(stream, index=False)
    response_content = stream.getvalue()
    
    return Response(
        content=response_content, 
        media_type="text/csv", 
        headers={"Content-Disposition": f"attachment; filename=classified_{jobId}.csv"}
    )

@router.post("/logs/realtime/ingest")
def ingest_realtime(log: dict = Body(...)):
    if "log_message" not in log:
        raise HTTPException(status_code=400, detail="Missing 'log_message'")
    
    result = ingest_realtime_log(log)
    return result

@router.get("/logs/realtime/peek")
async def peek_realtime_logs(limit: int = 20):
    """
    Helper endpoint for polling clients (like Streamlit) to get recent logs.
    """
    start = max(0, len(realtime_logs) - limit)
    return realtime_logs[start:]

@router.get("/stats")
async def get_dashboard_stats():
    return get_stats()

@router.websocket("/logs/realtime/stream")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    try:
        last_index = len(realtime_logs)
        # Send recent history first
        start_index = max(0, last_index - 10)
        for log in realtime_logs[start_index:last_index]:
             await websocket.send_json(log)
             
        while True:
            current_len = len(realtime_logs)
            if current_len > last_index:
                for i in range(last_index, current_len):
                    await websocket.send_json(realtime_logs[i])
                last_index = current_len
            
            await asyncio.sleep(0.5) 
    except Exception as e:
        print(f"WS Error: {e}")
