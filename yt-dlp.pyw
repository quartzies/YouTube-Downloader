import tkinter as tk,subprocess as sp,os,json,threading,time
from tkinter import messagebox as mb,filedialog as fd
from datetime import datetime
CF="config.json"
D={"ytdlp_path":r"C:\ffmpeg\bin\yt-dlp.exe","ffmpeg_path":r"C:\ffmpeg\bin","output_folder_enabled":False,"output_folder_path":"","save_details_enabled":False,"audio_mode":"mp3"}
OUT=os.path.expanduser(r"~\Downloads\YouTube")
NW=getattr(sp,"CREATE_NO_WINDOW",0)
def run(c):return sp.run(c,capture_output=True,text=True,encoding="utf-8",errors="replace",creationflags=NW)
def load():
    try:
        with open(CF,encoding="utf-8")as f:return{**D,**json.load(f)}
    except(OSError,ValueError):return D.copy()
def save(*_):
    try:
        with open(CF,"w",encoding="utf-8")as f:json.dump({"ytdlp_path":yv.get().strip(),"ffmpeg_path":fv.get().strip(),"output_folder_enabled":bool(cpv.get()),"output_folder_path":cpe.get().strip(),"save_details_enabled":bool(sdv.get()),"audio_mode":amv.get()},f,indent=2)
    except OSError:pass
cfg=load()
def details(p):
    if not p.endswith(".info.json"):return
    try:
        with open(p,encoding="utf-8")as f:d=json.load(f)
        try:ud=datetime.strptime(d.get("upload_date"),"%Y%m%d").strftime("%b %d, %Y")
        except(TypeError,ValueError):ud=d.get("upload_date")or"Unknown"
        with open(p[:-10]+".txt","w",encoding="utf-8")as f:
            f.write(f"Video URL: {d.get('webpage_url','')}\nVideo name: {d.get('title','')}\nUpload date: {ud}\nDescription:\n\n{d.get('description') or ''}")
        os.remove(p)
    except(OSError,ValueError):pass
def proc_details(od,t0,printed):
    for p in printed:
        c=os.path.splitext(p)[0]+".info.json"
        if os.path.exists(c):details(c)
    try:
        for n in os.listdir(od):
            if n.endswith(".info.json"):
                f=os.path.join(od,n)
                if os.path.getmtime(f)>=t0-2:details(f)
    except OSError:pass
def ui(fn):root.after(0,fn)
def done():dlb.config(state="normal");st.config(text="")
def download(yt,ff,url,fmt,am,od,ck,sd):
    os.makedirs(od,exist_ok=True)
    c=[yt,"--encoding","utf-8","--ffmpeg-location",ff,"--js-runtimes","node","--no-warnings"]
    if ck:c+=["--cookies",ck]
    if fmt=="audio":c+=["-f","bestaudio[ext=webm]/bestaudio"]+(["--extract-audio","--audio-format","mp3"]if am=="mp3"else[])
    else:c+=["-f","bestvideo+bestaudio","--merge-output-format","mp4"]
    c+=["--output",os.path.join(od,"%(title)s.%(ext)s")]+(["--write-info-json"]if sd else[])+["--print","after_move:filepath",url]
    t0=time.time()
    try:
        r=run(c)
        if r.returncode:raise RuntimeError
        if sd:proc_details(od,t0,[l.strip()for l in r.stdout.splitlines()if l.strip()])
        def ok():
            mb.showinfo("Success",f"Downloaded to:\n{od}");os.startfile(od)
        ui(ok)
    except Exception:ui(lambda:mb.showerror("Error","Download failed. Check the URL, paths, or cookies file."))
    finally:ui(done)
def start():
    yt,ff,url=yv.get().strip(),fv.get().strip(),ue.get().strip()
    if not os.path.isfile(yt):return mb.showerror("Error","Invalid yt-dlp executable path.")
    if not os.path.isdir(ff):return mb.showerror("Error","Invalid FFmpeg folder path.")
    if not url:return mb.showerror("Error","Enter a URL.")
    cu,cp,ck,cki=bool(cpv.get()),cpe.get().strip(),bool(ckv.get()),cke.get().strip()
    if cu and not os.path.isdir(cp):return mb.showerror("Error","Custom output path is invalid.")
    if ck and not os.path.isfile(cki):return mb.showerror("Error","Cookies file path is invalid.")
    save();dlb.config(state="disabled");st.config(text="Downloading...")
    threading.Thread(target=download,args=(yt,ff,url,fmv.get(),amv.get(),cp if cu else OUT,cki if ck else"",bool(sdv.get())),daemon=True).start()
def update():
    yt=yv.get().strip()
    if not os.path.isfile(yt):return mb.showerror("Error","Invalid yt-dlp executable path.")
    ub.config(state="disabled");st.config(text="Updating yt-dlp...")
    def w():
        try:r=run([yt,"-U"]);m=(r.stdout+r.stderr).strip()or"Done."
        except OSError as e:m=str(e)
        def f():ub.config(state="normal");st.config(text="");mb.showinfo("Update yt-dlp",m)
        ui(f)
    threading.Thread(target=w,daemon=True).start()
def setst(ws,on):
    for w in ws:w.config(state="normal"if on else"disabled")
def tcp():setst([cpe,cpb],cpv.get());save()
def tck():setst([cke,ckb],ckv.get())
def tfmt():setst(amr,fmv.get()=="audio")
def fill(e,v):e.config(state="normal");e.delete(0,tk.END);e.insert(0,v)
def bfile(var,ft):
    f=fd.askopenfilename(filetypes=ft)
    if f:var.set(f)
def bfolder(var):
    f=fd.askdirectory()
    if f:var.set(f)
def bcp():
    f=fd.askdirectory()
    if f:fill(cpe,f);save()
def bck():
    f=fd.askopenfilename(filetypes=[("Cookies file","*.txt"),("All files","*.*")])
    if f:fill(cke,f)
def row(var=None,cmd=None,**k):
    fr=tk.Frame(root);e=tk.Entry(fr,width=45,**({"textvariable":var}if var else{}),**k);e.pack(side="left")
    b=tk.Button(fr,text="Browse",command=cmd,**k);b.pack(side="left",padx=5);fr.pack(pady=5);return e,b
root=tk.Tk();root.title("YouTube Downloader");root.geometry("480x680");root.resizable(False,False)
yv=tk.StringVar(value=cfg["ytdlp_path"]);fv=tk.StringVar(value=cfg["ffmpeg_path"])
tk.Label(root,text="yt-dlp Path:").pack(pady=(10,0))
row(yv,lambda:bfile(yv,[("Executable files","*.exe"),("All files","*.*")]))
ub=tk.Button(root,text="Update yt-dlp",command=update);ub.pack()
tk.Label(root,text="FFmpeg Folder:").pack(pady=(5,0))
row(fv,lambda:bfolder(fv))
tk.Label(root,text="YouTube URL:").pack(pady=5)
ue=tk.Entry(root,width=60);ue.pack(pady=5)
fmv=tk.StringVar(value="audio");ff_=tk.Frame(root)
for t,v in(("Audio","audio"),("Video","video")):tk.Radiobutton(ff_,text=t,variable=fmv,value=v,command=tfmt).pack(side="left",padx=10)
ff_.pack()
amv=tk.StringVar(value=cfg["audio_mode"]);af=tk.Frame(root)
amr=[tk.Radiobutton(af,text=t,variable=amv,value=v,command=save)for t,v in(("WebM (lossless)","webm"),("MP3 (transcoded)","mp3"))]
for r_ in amr:r_.pack(side="left",padx=10)
af.pack(pady=(5,0))
cpv=tk.IntVar(value=int(cfg["output_folder_enabled"]))
tk.Checkbutton(root,text="Custom output folder",variable=cpv,command=tcp).pack(pady=(10,0))
cpe,cpb=row(None,bcp);cpe.insert(0,cfg["output_folder_path"])
ckv=tk.IntVar()
tk.Checkbutton(root,text="Use cookies file",variable=ckv,command=tck).pack(pady=(10,0))
cke,ckb=row(None,bck,state="disabled")
sdv=tk.IntVar(value=int(cfg["save_details_enabled"]))
tk.Checkbutton(root,text="Save details",variable=sdv,command=save).pack(pady=(10,0))
dlb=tk.Button(root,text="Download",command=start);dlb.pack(pady=15)
st=tk.Label(root,text="",fg="blue");st.pack()
setst([cpe,cpb],cpv.get());tfmt()
yv.trace_add("write",save);fv.trace_add("write",save)
root.mainloop()
