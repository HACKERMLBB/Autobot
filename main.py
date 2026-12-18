import os
import time
import json
import base64
import hashlib
import threading
import requests
import subprocess
from datetime import datetime
from flask import Flask, jsonify

# ============ PUT YOUR OWN LIVE LINKS HERE ============
# ඔයාගේම Stream එකේ Link එක විතරක් දාන්න
LINKS = [
    "https://your-website.com/live-1",
    "https://your-website.com/live-2",
    "https://your-website.com/live-3",
]
# =============================================

MIXDROP_API_KEY = os.getenv('MIXDROP_API_KEY')
MIXDROP_EMAIL = os.getenv('MIXDROP_EMAIL')
MIXDROP_FOLDER_ID = os.getenv('MIXDROP_FOLDER_ID')
PORT = int(os.getenv('PORT', 10000))
LINKS_FILE = "mixdrop_links.json"
recording_links = set()

app_web = Flask(__name__)

# ============ CAM SHOW RECORDER - CREATED BY META AI ============
HTML_PAGE = """
<!DOCTYPE html>
<html>
<head>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Cam Show Recorder</title>
<script src="https://cdn.jsdelivr.net/npm/hls.js@latest"></script>
<style>
*{box-sizing:border-box}
body{background:#0B0B12;color:white;font-family:Arial;margin:0;padding:0}
.top{padding:16px;display:flex;align-items:center;gap:8px;font-weight:bold;font-size:20px}
.top span{color:#8B5CF6}
.nav{display:flex;gap:10px;padding:0 14px;overflow-x:auto;white-space:nowrap}
.nav div{background:#1A1A2E;padding:10px 16px;border-radius:20px;font-size:14px}
.nav .active{background:#2A2A4A;border:1px solid #4A3AFF}
.card{background:#15151F;border:1px solid #2A2A3A;border-radius:14px;padding:14px;margin:14px}
.bar{height:8px;background:#2A2A3A;border-radius:10px;overflow:hidden}
.bar div{width:15%;height:100%;background:linear-gradient(90deg,#8B5CF6,#4A9DFF)}
.trial{border:1px solid #C9A227;color:#E8C547;border-radius:12px;padding:6px 14px;display:inline-block;font-size:13px;font-weight:bold}
.notice{background:#1E1B12;border:1px solid #C9A227;border-radius:14px;padding:16px;margin:14px}
.notice h3{margin:0 0 8px 0;font-size:18px}
.btn{background:#7C5CFF;color:white;border:none;padding:10px 20px;border-radius:10px;font-size:15px;font-weight:bold}
.hero{background:linear-gradient(135deg,#2A1A5E,#3B2A8F 45%,#1E3A8A);border-radius:16px;padding:22px 18px;margin:14px}
.hero h1{font-size:32px;line-height:1.1;margin:0}
.hero p{color:#D0D0E8;font-size:14px}
video{width:100%;max-width:800px;background:black;border-radius:14px;border:1px solid #2A2A3A}
.wrap{max-width:800px;margin:auto;padding-bottom:30px}
.replay{background:#15151F;border:1px solid #2A2A3A;border-radius:12px;padding:12px;margin:10px 0;text-align:left}
.replay a{color:#00D4FF;text-decoration:none;font-weight:bold}
.live-dot{color:#FF2D55;font-weight:bold}
.searchbar{background:#15151F;border:1px solid #2A2A3A;border-radius:12px;padding:10px;margin:14px;display:flex;gap:10px;color:#888}
.footer{text-align:center;color:#888;font-size:12px;padding:20px}
</style>
</head>
<body>
<div class="wrap">
<div class="top">☁️ <span>recordcloud.bot</span></div>
<div class="nav"><div class="active">🏠 Home</div><div>📶 Streamers</div><div>◎ My Records</div></div>
<div class="card">
<b>Cloud storage</b>
<div class="bar" style="margin:12px 0"><div></div></div>
<p style="color:#999;margin:0">MixDrop Storage - Auto Upload</p>
<span class="trial">LIVE</span>
<span style="float:right;color:#999;font-size:13px">Cam Show Recorder</span>
</div>
<div class="searchbar">🔍 &nbsp; Search replays...</div>
<div class="hero">
<h1>Your Moments<br>in the Cloud</h1>
<p>Streams, live videos, clips and more - All in one place.</p>
</div>
<div class="card">
<p><span class="live-dot">● LIVE NOW</span></p>
<video id="video" controls autoplay muted playsinline></video>
<br><br><button class="btn" onclick="loadLive()">Reload Live</button>
<div id="live_list" style="margin-top:10px"></div>
</div>
<div class="notice">
<h3>Your live is recording automatically.</h3>
<p style="color:#CCC;font-size:14px;margin:0">1 Hour = 1 Part. Auto upload to MixDrop with AI title.</p>
<br><button class="btn" onclick="loadReplays()">Refresh Replays</button>
</div>
<div class="card"><h2 style="margin:0">Replay - MixDrop Links</h2><div id="replays">Loading...</div></div>
<p class="footer">Cam Show Recorder created by Meta AI</p>
</div>
<script>
async function loadLive(){
  let r = await fetch('/get_live'); let d = await r.json();
  let v = document.getElementById('video');
  let list = document.getElementById('live_list');
  if(d.lives && d.lives.length>0){
    list.innerHTML = d.lives.map((x,i)=>`<button class="btn" style="margin:3px" onclick="playLive(${i})">Live ${i+1}</button>`).join('');
    window.allLives = d.lives;
    playLive(0);
  }
}
function playLive(i){
  let m = window.allLives[i]; let v = document.getElementById('video');
  if(Hls.isSupported()){ let hls=new Hls(); hls.loadSource(m); hls.attachMedia(v); }
  else if(v.canPlayType('application/vnd.apple.mpegurl')){ v.src=m; }
}
async function loadReplays(){
  let r = await fetch('/get_replays'); let d = await r.json();
  let html = '';
  if(d.length==0) html='<p style="color:#999">No replays yet.</p>';
  d.slice().reverse().forEach(x=>{ html += `<div class="replay"><b>${x.title}</b><br><a href="${x.link}" target="_blank">▶ Watch Replay</a> - ${x.date}</div>`; });
  document.getElementById('replays').innerHTML = html;
}
loadLive(); loadReplays(); setInterval(loadReplays, 30000);
</script>
</body>
</html>
"""

@app_web.route('/')
def home(): return HTML_PAGE

@app_web.route('/get_live')
def get_live():
    lives = []
    for url in LINKS:
        if not url or "your-website" in url: continue
        m3u8 = get_m3u8_link(url)
        if m3u8: lives.append(m3u8)
    return jsonify({"lives": lives})

@app_web.route('/get_replays')
def get_replays():
    if os.path.exists(LINKS_FILE):
        try:
            with open(LINKS_FILE) as f: return jsonify(json.load(f))
        except: return jsonify([])
    return jsonify([])

@app_web.route('/health')
def health(): return "OK", 200
def run_web(): app_web.run(host="0.0.0.0", port=PORT)

def save_replay(title, link):
    data = []
    if os.path.exists(LINKS_FILE):
        try:
            with open(LINKS_FILE) as f: data = json.load(f)
        except: data = []
    data.append({"title": title, "link": link, "date": datetime.now().strftime("%Y-%m-%d %H:%M")})
    with open(LINKS_FILE, 'w') as f: json.dump(data, f, indent=2)

def get_m3u8_link(url):
    try:
        result = subprocess.run(['yt-dlp', '-g', '--no-warnings', '--no-playlist', '-S', 'res:480', url], capture_output=True, text=True, timeout=30)
        out = result.stdout.strip()
        if not out: return None
        m3u8 = out.split('\n')[0]
        return m3u8 if m3u8.startswith('http') else None
    except: return None

def get_duration(file_path):
    try:
        result = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'default=noprint_wrappers=1:nokey=1', file_path], capture_output=True, text=True)
        return float(result.stdout.strip())
    except: return 0

def extract_frames(video_path):
    frames = []
    duration = get_duration(video_path)
    if duration <= 0: duration = 60
    times = [duration * 0.15, duration * 0.5, duration * 0.85]
    os.makedirs('frames', exist_ok=True)
    for i, t in enumerate(times):
        out = f"frames/frame_{i}.jpg"
        subprocess.run(['ffmpeg', '-y', '-ss', str(int(t)), '-i', video_path, '-vframes', '1', '-q:v', '3', out], capture_output=True)
        if os.path.exists(out):
            frames.append(out)
    return frames

def clean_title(title):
    if not title: return None
    safe = "".join(c for c in title if c.isalnum() or c in (' ', '-', '_', '|')).strip()[:60]
    safe = safe.replace('\n', ' ').strip()
    return safe if len(safe) > 5 else None

def ai_generate_title(video_path):
    try:
        frames = extract_frames(video_path)
        if not frames: return None
        images = []
        for f in frames:
            with open(f, 'rb') as img:
                b64 = base64.b64encode(img.read()).decode('utf-8')
            images.append({"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64}"}})
            try: os.remove(f)
            except: pass
        payload = {
            "model": "openai",
            "messages": [{"role": "user", "content": [
                {"type": "text", "text": "You are watching a cam show stream frames. Return ONLY one short clean title, max 60 characters, no quotes, no hashtags. Example: Evening Talk Show Live Cam"},
                *images
            ]}]
        }
        r = requests.post("https://text.pollinations.ai/openai", json=payload, timeout=90)
        data = r.json()
        title = data['choices'][0]['message']['content'].strip()
        print(f"Free AI Title: {title}")
        return clean_title(title)
    except Exception as e:
        print(f"Free AI Failed: {e}")
        return None

def upload_to_mixdrop(file_path):
    try:
        url = "https://ul.mixdrop.ag/api"
        with open(file_path, 'rb') as f:
            files = {'file': (os.path.basename(file_path), f)}
            data = {'email': MIXDROP_EMAIL, 'key': MIXDROP_API_KEY}
            if MIXDROP_FOLDER_ID:
                data['folder'] = MIXDROP_FOLDER_ID
            r = requests.post(url, files=files, data=data, timeout=None)
            res = r.json()
            if res.get('success'):
                return f"https://mixdrop.ag/f/{res['result']['fileref']}"
            print(f"MixDrop Failed: {r.text}")
            return None
    except Exception as e:
        print(f"Upload Failed: {e}")
        return None

def record_live(url):
    if url in recording_links: return
    recording_links.add(url)
    try:
        print(f"LIVE STARTED: {url}")
        os.makedirs('downloads', exist_ok=True)
        part_no = 0
        while True:
            m3u8 = get_m3u8_link(url)
            if not m3u8:
                print("LIVE ENDED")
                break
            part_no += 1
            date_str = datetime.now().strftime("%Y-%m-%d")
            # hash fix - hash() වෙනස් වෙන නිසා md5 භාවිතා කරනවා
            url_hash = hashlib.md5(url.encode()).hexdigest()[:8]
            temp_file = f"downloads/temp_{url_hash}_part_{part_no}.mp4"
            print(f"Recording Part {part_no} - 1 Hour...")
            cmd = ['ffmpeg', '-y', '-reconnect', '1', '-reconnect_streamed', '1', '-reconnect_delay_max', '3', '-i', m3u8, '-t', '3600', '-c', 'copy', '-bsf:a', 'aac_adtstoasc', temp_file]
            try: subprocess.run(cmd, capture_output=True, timeout=3800)
            except: print(f"Part {part_no} Timeout")

            if not os.path.exists(temp_file) or os.path.getsize(temp_file) < 100000:
                try: os.remove(temp_file)
                except: pass
                time.sleep(3)
                if get_m3u8_link(url):
                    continue
                else:
                    break

            print("Checking video and generating title...")
            ai_title = ai_generate_title(temp_file)
            if not ai_title:
                ai_title = f"Cam Show Live {date_str}"
            final_name = f"{ai_title} - {date_str} - Part {part_no} (1 Hour).mp4"
            final_file = f"downloads/{final_name}"
            os.rename(temp_file, final_file)
            size_mb = os.path.getsize(final_file) / (1024*1024)
            print(f"Uploading to MixDrop: {final_name} - {size_mb:.1f} MB")
            link = upload_to_mixdrop(final_file)
            print(f"MixDrop Link: {link}")
            if link:
                save_replay(final_name, link)
            try: os.remove(final_file)
            except: pass
            time.sleep(3)
            if not get_m3u8_link(url):
                break
        print("Finished")
    finally:
        recording_links.discard(url)

def main():
    threading.Thread(target=run_web, daemon=True).start()
    print("Cam Show Recorder Started - Created by Meta AI")
    while True:
        try:
            for url in LINKS:
                if not url or "your-website" in url: continue
                if url in recording_links: continue
                if get_m3u8_link(url):
                    threading.Thread(target=record_live, args=(url,), daemon=True).start()
        except Exception as e:
            print(f"Monitor Error: {e}")
        time.sleep(60)

if __name__ == "__main__":
    main()
