# Blob Storage API for User Images and Videos

A FastAPI-based backend service for storing and retrieving user images and videos in Azure Blob Storage, organized by candidate ID.

## Features

- ✅ Upload user images by candidate ID
- ✅ Upload user videos by candidate ID
- ✅ Fetch user images by candidate ID
- ✅ Fetch user videos by candidate ID
- ✅ Automatic file type validation
- ✅ Modular design for easy integration
- ✅ Built-in Swagger UI documentation
- ✅ CORS support for frontend integration

## Prerequisites

- Python 3.8+
- Azure Storage Account with connection string
- pip (Python package manager)

## Quick Start

### 1. Install Dependencies

```bash
# Create virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
# venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Azure Storage

1. Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```

2. Edit `.env` and add your Azure Storage connection string:
   ```
   AZURE_STORAGE_CONNECTION_STRING=DefaultEndpointsProtocol=https;AccountName=your_account;AccountKey=your_key;EndpointSuffix=core.windows.net
   ```

   **How to get your connection string:**
   - Go to [Azure Portal](https://portal.azure.com)
   - Navigate to your Storage Account
   - Go to "Access keys" under Security + networking
   - Copy "Connection string" from key1 or key2

### 3. Run the Server

```bash
uvicorn main:app --reload
```

The server will start at `http://localhost:8000`

## API Documentation

Once the server is running, access the interactive API documentation:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## API Endpoints

### 1. Upload User Image
```http
POST /api/upload/image/{candidate_id}
Content-Type: multipart/form-data

file: <image_file>
```

**Supported formats**: jpg, jpeg, png, gif, bmp, webp

**Example using curl:**
```bash
curl -X POST "http://localhost:8000/api/upload/image/CAND123" \
  -F "file=@/path/to/image.jpg"
```

**Response:**
```json
{
  "candidate_id": "CAND123",
  "blob_name": "CAND123.jpg",
  "blob_url": "https://your-storage.blob.core.windows.net/user-images/CAND123.jpg",
  "container": "user-images",
  "message": "Image uploaded successfully"
}
```

### 2. Upload User Video
```http
POST /api/upload/video/{candidate_id}
Content-Type: multipart/form-data

file: <video_file>
```

**Supported formats**: mp4, avi, mov, wmv, flv, mkv, webm

**Example using curl:**
```bash
curl -X POST "http://localhost:8000/api/upload/video/CAND123" \
  -F "file=@/path/to/video.mp4"
```

**Response:**
```json
{
  "candidate_id": "CAND123",
  "blob_name": "CAND123.mp4",
  "blob_url": "https://your-storage.blob.core.windows.net/user-videos/CAND123.mp4",
  "container": "user-videos",
  "message": "Video uploaded successfully"
}
```

### 3. Fetch User Image
```http
GET /api/fetch/image/{candidate_id}
```

**Example using curl:**
```bash
curl "http://localhost:8000/api/fetch/image/CAND123" --output image.jpg
```

Returns the image file directly with appropriate content-type header.

### 4. Fetch User Video
```http
GET /api/fetch/video/{candidate_id}
```

**Example using curl:**
```bash
curl "http://localhost:8000/api/fetch/video/CAND123" --output video.mp4
```

Returns the video file directly with appropriate content-type header.

## Integration Guide

### Integrating into Existing FastAPI Backend

This module is designed to be easily integrated into your existing FastAPI application:

1. **Copy the blob service module:**
   ```bash
   cp blob_service.py /path/to/your/backend/
   ```

2. **Install dependencies in your project:**
   ```bash
   pip install azure-storage-blob python-dotenv
   ```

3. **Import and use in your FastAPI app:**
   ```python
   from blob_service import BlobStorageService
   from fastapi import FastAPI, File, UploadFile
   
   app = FastAPI()
   blob_service = BlobStorageService()
   
   @app.post("/upload/image/{candidate_id}")
   async def upload_image(candidate_id: str, file: UploadFile = File(...)):
       file_content = await file.read()
       result = blob_service.upload_image(candidate_id, file_content, file.filename)
       return result
   ```

4. **Add environment variables to your `.env`:**
   ```
   AZURE_STORAGE_CONNECTION_STRING=your_connection_string
   ```

## File Storage Structure

Files are stored in Azure Blob Storage with the following structure:

```
Storage Account
├── user-images/          (container)
│   ├── CAND123.jpg
│   ├── CAND456.png
│   └── ...
└── user-videos/          (container)
    ├── CAND123.mp4
    ├── CAND456.mov
    └── ...
```

Each file is named using the candidate ID plus the original file extension. If a new file is uploaded for the same candidate ID, it will overwrite the previous file.

## Error Handling

The API returns appropriate HTTP status codes:

- `200 OK` - Successful operation
- `400 Bad Request` - Invalid file format or missing parameters
- `404 Not Found` - File not found for the given candidate ID
- `500 Internal Server Error` - Server or Azure storage errors

## Testing

### Using Swagger UI (Recommended)

1. Start the server: `uvicorn main:app --reload`
2. Open http://localhost:8000/docs
3. Try out the endpoints directly from the browser

### Using curl

**Upload an image:**
```bash
curl -X POST "http://localhost:8000/api/upload/image/TEST001" \
  -F "file=@test_image.jpg"
```

**Fetch the image:**
```bash
curl "http://localhost:8000/api/fetch/image/TEST001" --output downloaded_image.jpg
```

**Upload a video:**
```bash
curl -X POST "http://localhost:8000/api/upload/video/TEST001" \
  -F "file=@test_video.mp4"
```

**Fetch the video:**
```bash
curl "http://localhost:8000/api/fetch/video/TEST001" --output downloaded_video.mp4
```

## Project Structure

```
blobImageVideo/
├── main.py                 # FastAPI application with API endpoints
├── blob_service.py         # Blob storage service module
├── requirements.txt        # Python dependencies
├── .env.example           # Environment variables template
├── .env                   # Your environment variables (create this)
└── README.md              # This file
```

## Security Considerations

1. **Never commit `.env` file** - It contains sensitive credentials
2. **Update CORS settings** - Change `allow_origins=["*"]` to your specific frontend URL in production
3. **Add authentication** - Consider adding JWT or API key authentication for production use
4. **File size limits** - Consider adding file size validation for large videos
5. **Rate limiting** - Add rate limiting to prevent abuse

## Troubleshooting

### "Blob storage service not initialized"
- Make sure your `.env` file exists and contains a valid `AZURE_STORAGE_CONNECTION_STRING`
- Verify your Azure Storage Account is active

### "Invalid image/video format"
- Check that your file has one of the supported extensions
- Ensure the file extension matches the actual file type

### Connection errors
- Verify your Azure Storage connection string is correct
- Check your internet connection
- Ensure your Azure Storage Account allows public access or has appropriate permissions

## License

MIT
