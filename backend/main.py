import os
import shutil
import uuid
from typing import List
from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from core.processor import parse_txt_subtitles, analyze_text, cut_video

app = FastAPI(title="SmartClip API")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files for outputs
app.mount("/outputs", StaticFiles(directory="outputs"), name="outputs")

class ClipResult(BaseModel):
    id: str
    title: str
    description: str
    url: str
    duration: str

@app.post("/process", response_model=List[ClipResult])
async def process_video(
    video: UploadFile = File(...),
    subtitle: UploadFile = File(...)
):
    task_id = str(uuid.uuid4())
    upload_dir = "uploads"
    output_dir = "outputs"
    
    # Save files with safe names (UUID only) to avoid ffmpeg encoding issues
    video_ext = os.path.splitext(video.filename)[1]
    sub_ext = os.path.splitext(subtitle.filename)[1]
    
    video_filename = f"{task_id}_video{video_ext}"
    sub_filename = f"{task_id}_sub{sub_ext}"
    
    video_path = os.path.join(upload_dir, video_filename)
    sub_path = os.path.join(upload_dir, sub_filename)
    
    with open(video_path, "wb") as buffer:
        shutil.copyfileobj(video.file, buffer)
        
    with open(sub_path, "wb") as buffer:
        shutil.copyfileobj(subtitle.file, buffer)
        
    # Process
    try:
        # 1. Parse subtitles
        with open(sub_path, "r", encoding="utf-8") as f:
            sub_content = f.read()
        
        subs = parse_txt_subtitles(sub_content)
        if not subs:
            raise HTTPException(status_code=400, detail="Could not parse subtitles. Ensure format is '[MM:SS] text' or similar.")
            
        # 2. Analyze
        segments = analyze_text(subs)
        
        # Cut video for each segment
        results = []
        for i, segment in enumerate(segments):
            output_filename = f"{task_id}_clip_{i}.mp4"
            output_path = os.path.join(output_dir, output_filename)
            
            # Cut video for each segment
            cut_video(video_path, segment['start'], segment['end'], output_path)
            
            results.append(ClipResult(
                id=f"{task_id}_{i}",
                title=segment['title'],
                description=segment['description'],
                url=f"http://localhost:8000/outputs/{output_filename}",
                duration=f"{int(segment['end'] - segment['start'])}s"
            ))
            
        return results

    except Exception as e:
        import traceback
        error_msg = f"Error: {str(e)}\n{traceback.format_exc()}"
        print(error_msg)
        with open("backend_error.log", "a") as f:
            f.write(error_msg + "\n")
        raise HTTPException(status_code=500, detail=str(e))
