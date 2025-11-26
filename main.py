from fastapi import FastAPI, File, UploadFile, HTTPException, Path
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from blob_service import BlobStorageService
import io

# Initialize FastAPI app
app = FastAPI(
    title="Blob Storage API",
    description="API for storing and retrieving user images and videos by candidate ID",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Update this with your frontend URL in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize blob storage service
try:
    blob_service = BlobStorageService()
except Exception as e:
    print(f"Warning: Failed to initialize blob storage service: {e}")
    print("Make sure AZURE_STORAGE_CONNECTION_STRING is set in .env file")
    blob_service = None


@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "message": "Blob Storage API",
        "version": "1.0.0",
        "endpoints": {
            "upload_image": "POST /api/upload/image/{candidate_id}",
            "upload_video": "POST /api/upload/video/{candidate_id}",
            "fetch_image": "GET /api/fetch/image/{candidate_id}",
            "fetch_video": "GET /api/fetch/video/{candidate_id}"
        }
    }


@app.post("/api/upload/image/{candidate_id}")
async def upload_image(
    candidate_id: str = Path(..., description="Unique candidate identifier"),
    file: UploadFile = File(..., description="Image file to upload")
):
    """
    Upload a user image associated with a candidate ID.
    
    - **candidate_id**: Unique identifier for the candidate
    - **file**: Image file (jpg, jpeg, png)
    """
    if not blob_service:
        raise HTTPException(status_code=500, detail="Blob storage service not initialized")
    
    try:
        # Read file content
        file_content = await file.read()
        
        # Upload to blob storage
        result = blob_service.upload_image(
            candidate_id=candidate_id,
            file_content=file_content,
            filename=file.filename
        )
        
        return result
    
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")


@app.post("/api/upload/video/{candidate_id}")
async def upload_video(
    candidate_id: str = Path(..., description="Unique candidate identifier"),
    file: UploadFile = File(..., description="Video file to upload")
):
    """
    Upload a user video associated with a candidate ID.
    
    - **candidate_id**: Unique identifier for the candidate
    - **file**: Video file (mp4, webm)
    """
    if not blob_service:
        raise HTTPException(status_code=500, detail="Blob storage service not initialized")
    
    try:
        # Read file content
        file_content = await file.read()
        
        # Upload to blob storage
        result = blob_service.upload_video(
            candidate_id=candidate_id,
            file_content=file_content,
            filename=file.filename
        )
        
        return result
    
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")


@app.get("/api/fetch/image/{candidate_id}")
async def fetch_image(
    candidate_id: str = Path(..., description="Unique candidate identifier")
):
    """
    Fetch a user image by candidate ID.
    
    - **candidate_id**: Unique identifier for the candidate
    """
    if not blob_service:
        raise HTTPException(status_code=500, detail="Blob storage service not initialized")
    
    try:
        result = blob_service.get_image(candidate_id)
        
        if result is None:
            raise HTTPException(
                status_code=404,
                detail=f"No image found for candidate ID: {candidate_id}"
            )
        
        content, content_type, filename = result
        
        return StreamingResponse(
            io.BytesIO(content),
            media_type=content_type,
            headers={
                "Content-Disposition": f"inline; filename={filename}"
            }
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Fetch failed: {str(e)}")


@app.get("/api/fetch/video/{candidate_id}")
async def fetch_video(
    candidate_id: str = Path(..., description="Unique candidate identifier")
):
    """
    Fetch a user video by candidate ID.
    
    - **candidate_id**: Unique identifier for the candidate
    """
    if not blob_service:
        raise HTTPException(status_code=500, detail="Blob storage service not initialized")
    
    try:
        result = blob_service.get_video(candidate_id)
        
        if result is None:
            raise HTTPException(
                status_code=404,
                detail=f"No video found for candidate ID: {candidate_id}"
            )
        
        content, content_type, filename = result
        
        return StreamingResponse(
            io.BytesIO(content),
            media_type=content_type,
            headers={
                "Content-Disposition": f"inline; filename={filename}"
            }
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Fetch failed: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
