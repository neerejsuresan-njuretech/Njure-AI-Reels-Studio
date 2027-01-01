from pathlib import Path
import json, re, subprocess, urllib.parse, urllib.request, uuid
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from voice import VOICES, generate_voice

ROOT=Path(__file__).resolve().parent
STATIC=ROOT/"static"
GENERATED=STATIC/"generated"
GENERATED.mkdir(parents=True,exist_ok=True)
app=FastAPI(title="Njure AI Reels Studio",version="0.5.0")
app.mount("/static",StaticFiles(directory=str(STATIC)),name="static")

class ScriptRequest(BaseModel):
    topic:str=Field(min_length=3,max_length=500)
    language:str="Malayalam"
    duration:int=30
    style:str="Cinematic"

def draft_script(topic,language,duration,style):
    if language=="English":
        lines=[f"Have you ever wondered about {topic}?",f"Today, let's explore {topic} and discover what makes it worth knowing.","Look closer, because the most interesting details are often the ones we overlook.","The key takeaway is simple: stay curious, question what you hear, and keep learning.","If this caught your attention, share it with someone who would enjoy it. Follow for more."]
    elif language=="Malayalam + English":
        lines=[f"{topic}യെക്കുറിച്ച് നിങ്ങൾ എപ്പോഴെങ്കിലും ചിന്തിച്ചിട്ടുണ്ടോ?",f"ഇന്ന് നമുക്ക് {topic} ഒന്ന് അടുത്തറിയാം. There is more to this than meets the eye.","ചെറിയ കാര്യങ്ങൾ പോലും വലിയൊരു കഥ പറയാം. So stay curious and keep exploring.","ഈ വിഷയം നിങ്ങൾക്ക് എന്താണ് തോന്നുന്നത്? നിങ്ങളുടെ അഭിപ്രായം കമന്റിൽ പറയൂ.","ഇത്തരത്തിലുള്ള വീഡിയോകൾക്കായി Njure AI Reels Studio-യെ follow ചെയ്യൂ."]
    else:
        lines=[f"{topic}യെക്കുറിച്ച് നിങ്ങൾ എപ്പോഴെങ്കിലും ചിന്തിച്ചിട്ടുണ്ടോ?",f"ഇന്ന് നമുക്ക് {topic}യെക്കുറിച്ച് കൂടുതൽ അറിയാം.","നമ്മൾ പലപ്പോഴും ശ്രദ്ധിക്കാതെ പോകുന്ന ചില കാര്യങ്ങളുണ്ട്. അവയാണ് ഈ വിഷയത്തെ കൂടുതൽ കൗതുകകരമാക്കുന്നത്.","അതുകൊണ്ട് കേട്ടതെല്ലാം വിശ്വസിക്കാതെ, അന്വേഷിച്ച് മനസ്സിലാക്കുക. അറിവാണ് നമ്മളെ മുന്നോട്ട് നയിക്കുന്നത്.","ഈ വിഷയം നിങ്ങൾക്ക് ഇഷ്ടമായെങ്കിൽ മറ്റുള്ളവരുമായി പങ്കുവെക്കൂ. കൂടുതൽ വീഡിയോകൾക്കായി ഫോളോ ചെയ്യൂ."]
    if style=="Mystery / thriller": lines[1]=f"But could there be a mystery behind {topic}?" if language=="English" else "പക്ഷേ, ഇതിന് പിന്നിൽ നമ്മൾ അറിയാത്ത ഒരു രഹസ്യമുണ്ടോ?"
    elif style=="Educational": lines[1]=f"Let's break {topic} down into a few simple ideas." if language=="English" else "ആദ്യം, ഈ വിഷയത്തിലെ പ്രധാന കാര്യങ്ങൾ ലളിതമായി മനസ്സിലാക്കാം."
    elif style=="Product promotion": lines[1]=f"Discover why {topic} could be a great choice." if language=="English" else "നിങ്ങൾ അന്വേഷിക്കുന്നതെല്ലാം ഒരിടത്ത് കണ്ടെത്താൻ ഇതാ ഒരു മികച്ച തിരഞ്ഞെടുപ്പ്."
    if duration>=60: lines.insert(-1,"A fresh perspective can reveal details we may have missed." if language=="English" else "ഒരു പുതിയ കാഴ്ചപ്പാടിൽ നിന്ന് ഈ വിഷയം നോക്കുമ്പോൾ കൂടുതൽ കാര്യങ്ങൾ മനസ്സിലാക്കാൻ കഴിയും.")
    if duration>=90: lines.insert(-1,"Every new detail gives us another reason to think more deeply." if language=="English" else "ഓരോ പുതിയ വിവരവും നമ്മുടെ ചിന്തയെ കൂടുതൽ ആഴമുള്ളതാക്കുന്നു.")
    return " ".join(lines)

@app.post("/api/script/generate")
def script_generate(payload:ScriptRequest):
    topic=" ".join(payload.topic.split()).strip(" .!?")
    if not topic: raise HTTPException(400,"Enter a topic first.")
    return {"status":"success","script":draft_script(topic,payload.language,payload.duration,payload.style),"generator":"offline-template"}

class VoiceRequest(BaseModel):
    text:str=Field(min_length=1,max_length=5000)
    voice:str="Malayalam female"
    style:str=Field(default="Natural, clear narration",max_length=300)

class ReelRequest(BaseModel):
    topic:str=Field(min_length=3,max_length=300)
    script:str=Field(min_length=1,max_length=5000)
    voice:str="Malayalam female"
    duration:int=30
    title:str=""

@app.get("/health")
def health(): return {"status":"ok","service":"njure-ai-reels-studio"}

@app.get("/api/voice/status")
def voice_status():
    return {"provider":"edge-tts","configured":True,"requires_internet":True,"voices":list(VOICES.keys()),"cost":"free community access; availability/terms may change"}

@app.post("/api/voice/generate")
def voice_generate(payload:VoiceRequest):
    try: return {"status":"success","audio_url":generate_voice(payload.text,payload.voice,payload.style),"format":"mp3"}
    except ValueError as exc: raise HTTPException(400,str(exc))
    except Exception as exc: raise HTTPException(502,f"Voice generation failed: {str(exc)[:300]}")

def commons_images(topic,limit=6):
    query=urllib.parse.urlencode({"action":"query","generator":"search","gsrsearch":f"filetype:bitmap {topic}","gsrnamespace":"6","gsrlimit":str(limit),"prop":"imageinfo","iiprop":"url|extmetadata","iiurlwidth":"1200","format":"json"})
    req=urllib.request.Request("https://commons.wikimedia.org/w/api.php?"+query,headers={"User-Agent":"NjureAIReelsStudio/0.5 (personal creative project)"})
    with urllib.request.urlopen(req,timeout=30) as res: data=json.loads(res.read().decode("utf-8"))
    assets=[]
    for page in data.get("query",{}).get("pages",{}).values():
        info=(page.get("imageinfo") or [{}])[0]
        url=info.get("thumburl") or info.get("url","")
        if url and info.get("mime","").startswith("image/") and info.get("mime") not in ("image/svg+xml","image/gif"):
            meta=info.get("extmetadata",{})
            artist=re.sub("<[^>]+>","",meta.get("Artist",{}).get("value","Unknown"))
            lic=meta.get("LicenseShortName",{}).get("value","Check source page")
            assets.append({"url":url,"name":page.get("title","Commons image"),"artist":artist,"license":lic,"page":info.get("descriptionurl","https://commons.wikimedia.org/")})
    return assets

@app.post("/api/reel/create")
def create_reel(payload:ReelRequest):
    if payload.duration not in (15,30,45,60,90): raise HTTPException(400,"Duration must be 15, 30, 45, 60 or 90 seconds.")
    token=uuid.uuid4().hex
    work=GENERATED/token
    work.mkdir(parents=True,exist_ok=True)
    try:
        assets=commons_images(payload.topic)
        if not assets: raise HTTPException(404,"No suitable Wikimedia Commons images found. Try a shorter, more specific topic.")
        local=[]
        for i,item in enumerate(assets):
            suffix=Path(urllib.parse.urlparse(item["url"]).path).suffix.lower()
            if suffix not in (".jpg",".jpeg",".png",".webp"): suffix=".jpg"
            dest=work/f"visual_{i:02d}{suffix}"
            req=urllib.request.Request(item["url"],headers={"User-Agent":"NjureAIReelsStudio/0.5"})
            with urllib.request.urlopen(req,timeout=45) as res: content=res.read(15*1024*1024+1)
            if len(content)<=15*1024*1024:
                dest.write_bytes(content); local.append((dest,item))
        if not local: raise HTTPException(502,"Images were found but could not be downloaded.")
        audio_url=generate_voice(payload.script,payload.voice)
        audio_path=STATIC/audio_url.removeprefix("/static/")
        seconds=payload.duration/len(local)
        segments=[]
        for i,(img,item) in enumerate(local):
            seg=work/f"part_{i:02d}.mp4"
            frames=max(1,int(seconds*30))
            vf=f"scale=1200:2134:force_original_aspect_ratio=increase,crop=1200:2134,zoompan=z='min(zoom+0.0008,1.12)':d={frames}:s=1080x1920:fps=30,setsar=1"
            cmd=["ffmpeg","-y","-hide_banner","-loglevel","error","-loop","1","-i",str(img),"-t",f"{seconds:.3f}","-vf",vf,"-an","-c:v","libx264","-preset","ultrafast","-crf","27","-pix_fmt","yuv420p",str(seg)]
            result=subprocess.run(cmd,capture_output=True,text=True,timeout=240)
            if result.returncode: raise RuntimeError(result.stderr[-900:])
            segments.append(seg)
        concat=work/"concat.txt"
        concat.write_text("".join(f"file '{p.as_posix()}'\n" for p in segments),encoding="utf-8")
        silent=work/"visuals.mp4"
        result=subprocess.run(["ffmpeg","-y","-hide_banner","-loglevel","error","-f","concat","-safe","0","-i",str(concat),"-c","copy",str(silent)],capture_output=True,text=True,timeout=240)
        if result.returncode: raise RuntimeError(result.stderr[-900:])
        output=GENERATED/f"{token}-reel.mp4"
        result=subprocess.run(["ffmpeg","-y","-hide_banner","-loglevel","error","-i",str(silent),"-i",str(audio_path),"-t",str(payload.duration),"-c:v","copy","-c:a","aac","-b:a","128k","-shortest",str(output)],capture_output=True,text=True,timeout=600)
        if result.returncode: raise RuntimeError(result.stderr[-1200:])
        credits=GENERATED/f"{token}-credits.txt"
        credits.write_text("Visual source credits (Wikimedia Commons)\n\n"+"\n".join(f"{x['name']} — {x['artist']} — {x['license']} — {x['page']}" for _,x in local),encoding="utf-8")
        return {"status":"success","video_url":f"/static/generated/{output.name}","audio_url":audio_url,"credits_url":f"/static/generated/{credits.name}","visual_count":len(local),"visual_source":"Wikimedia Commons","render":"animated image montage; not AI-generated video footage","resolution":"1080x1920"}
    except HTTPException: raise
    except Exception as exc: raise HTTPException(502,f"Video creation failed: {str(exc)[:600]}")
    finally:
        for f in work.glob("*"): f.unlink(missing_ok=True)
        work.rmdir()

@app.get("/",response_class=HTMLResponse)
def home(): return (STATIC/"index.html").read_text(encoding="utf-8")
