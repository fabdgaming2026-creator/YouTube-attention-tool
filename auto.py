import base64, datetime as dt, json, os, pathlib, subprocess, urllib.request

ROOT = pathlib.Path(".")
CFG = json.loads((ROOT / "settings.json").read_text(encoding="utf-8"))
BD = dt.timezone(dt.timedelta(hours=6))

def gemini(parts):
    url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-flash-latest:generateContent"
    body = {"contents": [{"parts": parts}], "generationConfig": {"responseMimeType": "application/json"}}
    req = urllib.request.Request(url, json.dumps(body).encode(),
        {"Content-Type": "application/json", "x-goog-api-key": os.environ["GEMINI_API_KEY"]})
    with urllib.request.urlopen(req, timeout=300) as r:
        d = json.load(r)
    return json.loads(d["candidates"][0]["content"]["parts"][0]["text"])

def analyse(song):
    audio = {"inline_data": {"mime_type": "audio/mpeg", "data": base64.b64encode(song.read_bytes()).decode()}}
    ask = ('Listen to this Bengali song. Return JSON: {"captions":[{"start":seconds,"end":seconds,"line":Bengali text}],'
           '"title":Bengali under 80 chars,"desc":Bengali,"tags":[strings]}. Captions must be exactly what is sung.')
    return gemini([audio, {"text": ask}])

def stamp(s):
    return f"{int(s//3600)}:{int(s//60%60):02}:{s%60:05.2f}"

def render(song, caps, start, length, w, h, out):
    ass = ["[Script Info]", f"PlayResX: {w}", f"PlayResY: {h}", "[V4+ Styles]",
           "Format: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,BorderStyle,Outline,Alignment,MarginL,MarginR,MarginV",
           f"Style: D,Noto Sans Bengali,{h//18 if w>h else w//12},&H00FFFFFF,&H00201030,1,3,2,40,40,{h//8}",
           "[Events]", "Format: Layer,Start,End,Style,Text"]
    for c in caps:
        a, b = max(0, float(c["start"]) - start), min(length, float(c["end"]) - start)
        if b > a:
            text = c["line"].replace("{", "").replace("}", "").replace("\n", " ")
            ass.append(f"Dialogue: 0,{stamp(a)},{stamp(b)},D,{text}")
    pathlib.Path("cap.ass").write_text("\n".join(ass), encoding="utf-8")
    images = sorted(p for p in ROOT.glob("images/*") if p.suffix.lower() in (".jpg", ".jpeg", ".png"))
    if images:
        bg = ["-loop", "1", "-i", str(images[dt.date.today().toordinal() % len(images)])]
        first = f"[0:v]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}[bg]"
    else:
        bg = ["-f", "lavfi", "-i", f"gradients=s={w}x{h}:c0=0x161238:c1=0x5b2a6e:speed=0.01"]
        first = "[0:v]null[bg]"
    graph = (f"{first};[1:a]showwaves=s={w}x{h//6}:mode=cline:colors=0xf2b84b,format=rgba[wave];"
             f"[bg][wave]overlay=0:{h//2}:shortest=1,ass=cap.ass,format=yuv420p[v]")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *bg, "-ss", str(start), "-t", str(length), "-i", str(song),
                    "-filter_complex", graph, "-map", "[v]", "-map", "1:a", "-t", str(length), "-r", "25",
                    "-c:v", "libx264", "-preset", "veryfast", "-c:a", "aac", out], check=True)

def make_song(topic):
    words = gemini([{"text": "শুদ্ধ বাংলায় একটি নতুন মৌলিক সুফি গান লেখো। বিষয়: " + topic +
        '. JSON দাও: {"lyrics": "[Verse] ও [Chorus] সহ ছোট লাইনের ১৬-২০ লাইন"}'}])["lyrics"]
    body = {"messages": [{"role": "user", "content": CFG["style"]}], "lyrics": words,
            "use_cot_language": False, "audio_config": {"vocal_language": "bn", "duration": 150, "format": "mp3"}}
    req = urllib.request.Request("https://api.acemusic.ai/v1/chat/completions", json.dumps(body).encode(),
        {"Content-Type": "application/json", "User-Agent": "sufi-auto/1.0",
         "Authorization": "Bearer " + os.environ["ACEMUSIC_API_KEY"]})
    with urllib.request.urlopen(req, timeout=900) as r:
        url = json.load(r)["choices"][0]["message"]["audio"][0]["audio_url"]["url"]
    song = ROOT / "today.mp3"
    song.write_bytes(base64.b64decode(url.split(",", 1)[1]))
    return song

def youtube():
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
    creds = Credentials(None, refresh_token=os.environ["YT_REFRESH_TOKEN"], client_id=os.environ["YT_CLIENT_ID"],
        client_secret=os.environ["YT_CLIENT_SECRET"], token_uri="https://oauth2.googleapis.com/token")
    yt = build("youtube", "v3", credentials=creds)
    name = yt.channels().list(part="snippet", mine=True).execute()["items"][0]["snippet"]["title"]
    if name.strip().lower() != CFG["channel"].strip().lower():
        raise SystemExit(f"ভুল চ্যানেল: {name}। নতুন refresh token নিন।")
    return yt

def upload(yt, path, meta, kind):
    from googleapiclient.http import MediaFileUpload
    status = {"privacyStatus": CFG["publish"], "selfDeclaredMadeForKids": False, "containsSyntheticMedia": True}
    hh, mm = map(int, CFG["times"][kind].split(":"))
    when = dt.datetime.now(BD).replace(hour=hh, minute=mm, second=0, microsecond=0)
    if CFG["publish"] == "public" and when > dt.datetime.now(BD) + dt.timedelta(minutes=10):
        status.update(privacyStatus="private", publishAt=when.isoformat())
    title = meta["title"][:80] + (" #Shorts" if kind != "long" else "")
    body = {"snippet": {"title": title, "description": meta["desc"], "tags": meta["tags"][:15], "categoryId": "10"},
            "status": status}
    r = yt.videos().insert(part="snippet,status", body=body,
        media_body=MediaFileUpload(path, mimetype="video/mp4", resumable=True)).execute()
    print("uploaded", kind, r["id"])

def main():
    today = dt.datetime.now(BD).date()
    log = ROOT / "done.json"
    state = json.loads(log.read_text()) if log.exists() else {}
    done = state.get(str(today), [])
    if len(done) >= 3:
        return print("আজকের ভিডিও আগেই তোলা হয়েছে")
    yt = youtube()
    topics = CFG["topics"]
    song = make_song(topics[today.toordinal() % len(topics)])
    meta = analyse(song)
    total = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                           "-of", "csv=p=0", str(song)]))
    jobs = [("long", 0, total, 1280, 720)]
    for kind, at in (("short1", .25), ("short2", .6)):
        start = min((float(c["start"]) for c in meta["captions"]), key=lambda s: abs(s - total * at), default=0)
        jobs.append((kind, start, min(45, total - start), 1080, 1920))
    for kind, start, length, w, h in jobs:
        if kind not in done:
            render(song, meta["captions"], start, length, w, h, f"{kind}.mp4")
            upload(yt, f"{kind}.mp4", meta, kind)
            done.append(kind)
            log.write_text(json.dumps({str(today): done}))

if __name__ == "__main__":
    main()
