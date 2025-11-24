import requests
import os

# Create dummy files
with open("test_video.mp4", "wb") as f:
    f.write(b"dummy video content") # This won't work with ffmpeg, need real video or mock
    
# Create a dummy small valid mp4 if possible or just mock the backend
# Since I can't easily create a valid mp4 binary here without a library, 
# I will create a text file and mock the backend response or just test the API structure.
# Actually, let's create a dummy text file.
with open("test_subs.txt", "w") as f:
    f.write("[00:00:01] Hello world\n[00:00:05] This is a highlight\n[00:00:10] End of video")

print("Created test files.")

# Test API
url = "http://localhost:8000/process"
files = {
    'video': ('test_video.mp4', open('test_subs.txt', 'rb'), 'video/mp4'), # Intentionally using txt as video to just test upload, ffmpeg will fail
    'subtitle': ('test_subs.txt', open('test_subs.txt', 'rb'), 'text/plain')
}

print("Sending request...")
try:
    response = requests.post(url, files=files)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.text}")
except Exception as e:
    print(f"Error: {e}")
