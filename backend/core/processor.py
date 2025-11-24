import os
import re
import subprocess
import math
import json
import requests
from typing import List, Dict, Tuple

# Volcengine API Setup
ARK_API_KEY = os.environ.get("ARK_API_KEY", "")
ARK_MODEL_ID = os.environ.get("ARK_MODEL_ID", "doubao-seed-1-6-251015")

def parse_timestamp(time_str: str) -> float:
    """Convert HH:MM:SS or MM:SS to seconds."""
    parts = time_str.strip().split(':')
    if len(parts) == 3:
        h, m, s = parts
        return int(h) * 3600 + int(m) * 60 + float(s)
    elif len(parts) == 2:
        m, s = parts
        return int(m) * 60 + float(s)
    return 0.0

def format_timestamp(seconds: float) -> str:
    """Convert seconds to HH:MM:SS."""
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    return f"{h:02d}:{m:02d}:{s:02d}"

def parse_txt_subtitles(content: str) -> List[Dict]:
    """
    Parse text file with timestamps.
    Supports various formats:
    - [HH:MM:SS] Text
    - HH:MM:SS Text
    - Speaker(HH:MM:SS): Text
    - Text only (will assign approximate timestamps if no timestamps found)
    """
    lines = content.split('\n')
    subs = []
    
    # Regex for timestamps
    # Matches HH:MM:SS or MM:SS
    timestamp_pattern = re.compile(r'(\d{1,2}:\d{2}(?::\d{2})?)')
    
    current_time = 0.0
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
            
        # Try to find a timestamp anywhere in the line
        match = timestamp_pattern.search(line)
        if match:
            time_str = match.group(1)
            start_time = parse_timestamp(time_str)
            # Remove timestamp from text to clean it up
            text = line.replace(time_str, "").replace("[]", "").replace("()", "").strip()
            # Remove leading/trailing punctuation often left after removing timestamp
            text = re.sub(r'^[:\.]+|[:\.]+$', '', text).strip()
            
            subs.append({'start': start_time, 'text': text})
            current_time = start_time
        else:
            # No timestamp found, treat as continuation or new line with estimated time
            # For now, just append to previous if exists, or start at current_time
            if subs:
                subs[-1]['text'] += " " + line
            else:
                subs.append({'start': current_time, 'text': line})
    
    # Fallback if absolutely no structure was found but we have content
    if not subs and content.strip():
        subs.append({'start': 0.0, 'text': content.strip()})
        
    return subs

def analyze_text(subs: List[Dict], target_duration: int = 180) -> List[Dict]:
    """
    Analyze subtitles to find highlights using Doubao API.
    Returns list of segments: {'start': float, 'end': float, 'title': str, 'description': str}
    """
    if not subs:
        return []

    # Prepare text for LLM
    # We can't send too much tokens if the video is very long. 
    # For MVP, let's send the whole text with timestamps if it's reasonable, 
    # or chunk it. Let's try sending it all formatted.
    
    transcript = ""
    for sub in subs:
        transcript += f"[{format_timestamp(sub['start'])}] {sub['text']}\n"
        
    # Truncate if too long (rough safety check, say 30k chars)
    if len(transcript) > 30000:
        transcript = transcript[:30000] + "...\n(Truncated)"

    system_prompt = """
    You are a professional video editor and a Xiaohongshu (Red Note) content expert. Your task is to identify the most shareable, viral-worthy highlight segments from the provided video transcript.
    
    Rules:
    1. **Content Selection**:
       - **INCLUDE**: Impromptu sharing, personal stories, emotional speeches, and insightful evaluations/feedback.
       - **EXCLUDE**: Meeting rules, housekeeping, generic introductions, roll calls, and boring administrative parts.
    2. **Segment Completeness**:
       - Ensure each segment has a clear beginning and end. Do not cut off sentences or thoughts.
       - Context is key. If a story starts at 00:01:00, don't start the clip at 00:01:10.
    3. **Quantity & Duration**:
       - Identify the TOP 5-10 highlight segments.
       - Each segment should be 1-3 minutes long.
    4. **Title & Description Style (Xiaohongshu Style)**:
       - **Language**: MUST be in **Simplified Chinese (简体中文)**.
       - **Title**: MUST be catchy, use emojis, clickbait-style hooks, and questions. Example: "🔥震惊！为什么你总是失败..." or "✨必看！普通人逆袭的秘密..."
       - **Description**: Engaging summary, use emotional language, and include relevant hashtags (e.g., #励志 #职场 #英语学习).
    5. Output MUST be a valid JSON LIST of objects in the following format:
    [
        {
            "start_time": "HH:MM:SS",
            "end_time": "HH:MM:SS",
            "title": "Title here",
            "description": "Description here"
        },
        ...
    ]
    """
    
    user_prompt = f"Here is the transcript:\n\n{transcript}"

    print("Calling Doubao API...")
    
    if not ARK_API_KEY:
        print("Warning: ARK_API_KEY not set. Using fallback heuristic.")
        return _analyze_text_heuristic(subs, target_duration)

    try:
        url = "https://ark.cn-beijing.volces.com/api/v3/chat/completions"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {ARK_API_KEY}"
        }
        data = {
            "model": ARK_MODEL_ID,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            "temperature": 0.7
        }
        
        response = requests.post(url, headers=headers, json=data, timeout=120)
        response.raise_for_status()
        
        result = response.json()
        content = result['choices'][0]['message']['content']
        
        # Parse JSON from content
        content = content.replace("```json", "").replace("```", "").strip()
        
        # Find the first [ and last ] to extract JSON list
        start_idx = content.find('[')
        end_idx = content.rfind(']')
        if start_idx != -1 and end_idx != -1:
            content = content[start_idx:end_idx+1]
        
        data_list = json.loads(content)
        
        segments = []
        for item in data_list:
            start_seconds = parse_timestamp(item['start_time'])
            end_seconds = parse_timestamp(item['end_time'])
            
            # Validate duration
            if end_seconds <= start_seconds:
                end_seconds = start_seconds + target_duration
            
            segments.append({
                'start': start_seconds,
                'end': end_seconds,
                'title': item['title'],
                'description': item['description']
            })
            
        return segments

    except Exception as e:
        print(f"API Error: {e}. Falling back to heuristic.")
        return _analyze_text_heuristic(subs, target_duration)

def _analyze_text_heuristic(subs: List[Dict], target_duration: int = 180) -> List[Dict]:
    """Fallback heuristic analysis"""
    total_duration = subs[-1]['start'] - subs[0]['start'] if len(subs) > 1 else 0
    
    # Return 3 segments if possible
    segments = []
    for i in range(3):
        start_time = (total_duration / 3) * i
        end_time = start_time + target_duration
        if start_time >= total_duration: break
        
        segments.append({
            'start': start_time,
            'end': end_time,
            'title': f"Highlight Part {i+1}",
            'description': f"Auto-generated highlight {i+1}"
        })
    
    return segments

def cut_video(video_path: str, start: float, end: float, output_path: str):
    """
    Cut video using ffmpeg.
    """
    duration = end - start
    cmd = [
        "ffmpeg", "-y",
        "-ss", str(start),
        "-i", video_path,
        "-t", str(duration),
        "-c:v", "libx264", "-c:a", "aac",
        "-strict", "experimental",
        output_path
    ]
    print(f"Running command: {' '.join(cmd)}")
    try:
        result = subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    except subprocess.CalledProcessError as e:
        print(f"FFmpeg Error: {e.stderr.decode()}")
        raise e
