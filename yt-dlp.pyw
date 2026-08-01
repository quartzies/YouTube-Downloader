import tkinter as tk
from tkinter import messagebox, filedialog
import subprocess
import os
import threading

CONFIG_FILE_YTDLP = "ytdlp_path.txt"
CONFIG_FILE_FFMPEG = "ffmpeg_path.txt"

def load_ytdlp_path():
    if os.path.exists(CONFIG_FILE_YTDLP):
        with open(CONFIG_FILE_YTDLP, "r") as f:
            return f.read().strip()
    return r"C:\ffmpeg\bin\yt-dlp.exe"

def load_ffmpeg_path():
    if os.path.exists(CONFIG_FILE_FFMPEG):
        with open(CONFIG_FILE_FFMPEG, "r") as f:
            return f.read().strip()
    return r"C:\ffmpeg\bin"

def save_ytdlp_path(*args):
    with open(CONFIG_FILE_YTDLP, "w") as f:
        f.write(ytdlp_path_var.get().strip())

def save_ffmpeg_path(*args):
    with open(CONFIG_FILE_FFMPEG, "w") as f:
        f.write(ffmpeg_path_var.get().strip())

DEFAULT_OUTPUT_DIR = os.path.expanduser(r"~\Downloads\YouTube")
os.makedirs(DEFAULT_OUTPUT_DIR, exist_ok=True)

def safe_filename(name, ext):
    invalid_chars = '<>:"/\\|?*'
    for ch in invalid_chars:
        name = name.replace(ch, '')
    if not name.lower().endswith(f'.{ext}'):
        name += f'.{ext}'
    return name

def run_download(ytdlp_exe, ffmpeg_dir, url, format_choice, use_custom_name, custom_name, use_custom_path, custom_path, use_cookies, cookies_path):
    output_dir = custom_path if use_custom_path else DEFAULT_OUTPUT_DIR
    os.makedirs(output_dir, exist_ok=True)

    if use_custom_name and custom_name.strip():
        filename = safe_filename(custom_name.strip(), format_choice)
        output_template = os.path.join(output_dir, filename)
    else:
        output_template = os.path.join(output_dir, "%(title)s.%(ext)s")

    cmd = [ytdlp_exe, "--ffmpeg-location", ffmpeg_dir, "--js-runtimes", "node"]

    if use_cookies and cookies_path.strip():
        cmd += ["--cookies", cookies_path.strip()]

    if format_choice == "mp3":
        cmd += ["-f", "bestaudio", "--extract-audio", "--audio-format", "mp3", "--output", output_template, url]
    else:
        cmd += ["-f", "bestvideo+bestaudio", "--merge-output-format", "mp4", "--output", output_template, url]

    try:
        subprocess.run(cmd, check=True)
        messagebox.showinfo("Success", f"Downloaded to:\n{output_dir}")
        os.startfile(output_dir)
    except subprocess.CalledProcessError:
        messagebox.showerror("Error", "Download failed. Check the URL, paths, or cookies file.")
    finally:
        download_button.config(state="normal")
        status_label.config(text="")

def start_download():
    ytdlp_exe = ytdlp_path_var.get().strip()
    ffmpeg_dir = ffmpeg_path_var.get().strip()
    
    if not os.path.isfile(ytdlp_exe):
        messagebox.showerror("Error", "Invalid yt-dlp executable path.")
        return
        
    if not os.path.isdir(ffmpeg_dir):
        messagebox.showerror("Error", "Invalid FFmpeg folder path.")
        return

    url = url_entry.get().strip()
    if not url:
        messagebox.showerror("Error", "Enter a URL.")
        return

    format_choice = format_var.get()
    use_custom_name = custom_name_var.get()
    custom_name = custom_name_entry.get()
    use_custom_path = custom_path_var.get()
    custom_path = custom_path_entry.get()
    use_cookies = cookies_var.get()
    cookies_path = cookies_entry.get()

    if use_custom_path and not os.path.isdir(custom_path):
        messagebox.showerror("Error", "Custom output path is invalid.")
        return

    if use_cookies and not os.path.isfile(cookies_path):
        messagebox.showerror("Error", "Cookies file path is invalid.")
        return

    download_button.config(state="disabled")
    status_label.config(text="Downloading...")

    threading.Thread(target=run_download, args=(
        ytdlp_exe, ffmpeg_dir, url, format_choice, use_custom_name, custom_name, use_custom_path, custom_path, use_cookies, cookies_path
    ), daemon=True).start()

def toggle_custom_name():
    state = "normal" if custom_name_var.get() else "disabled"
    custom_name_entry.config(state=state)

def toggle_custom_path():
    state = "normal" if custom_path_var.get() else "disabled"
    custom_path_entry.config(state=state)
    browse_path_button.config(state=state)

def toggle_cookies():
    state = "normal" if cookies_var.get() else "disabled"
    cookies_entry.config(state=state)
    browse_cookies_button.config(state=state)

def browse_ytdlp():
    file_selected = filedialog.askopenfilename(filetypes=[("Executable files", "*.exe"), ("All files", "*.*")])
    if file_selected:
        ytdlp_path_var.set(file_selected)

def browse_ffmpeg():
    folder_selected = filedialog.askdirectory()
    if folder_selected:
        ffmpeg_path_var.set(folder_selected)

def browse_folder():
    folder_selected = filedialog.askdirectory()
    if folder_selected:
        custom_path_entry.delete(0, tk.END)
        custom_path_entry.insert(0, folder_selected)

def browse_cookies():
    file_selected = filedialog.askopenfilename(filetypes=[("Cookies file", "*.txt"), ("All files", "*.*")])
    if file_selected:
        cookies_entry.delete(0, tk.END)
        cookies_entry.insert(0, file_selected)

root = tk.Tk()
root.title("YouTube Downloader")
root.geometry("480x540")
root.resizable(False, False)

ytdlp_path_var = tk.StringVar(value=load_ytdlp_path())
ytdlp_path_var.trace_add("write", save_ytdlp_path)

tk.Label(root, text="yt-dlp Path:").pack(pady=(10, 0))
frame_ytdlp = tk.Frame(root)
ytdlp_entry = tk.Entry(frame_ytdlp, width=45, textvariable=ytdlp_path_var)
ytdlp_entry.pack(side="left")
tk.Button(frame_ytdlp, text="Browse", command=browse_ytdlp).pack(side="left", padx=5)
frame_ytdlp.pack(pady=5)

ffmpeg_path_var = tk.StringVar(value=load_ffmpeg_path())
ffmpeg_path_var.trace_add("write", save_ffmpeg_path)

tk.Label(root, text="FFmpeg Folder:").pack(pady=(5, 0))
frame_ffmpeg = tk.Frame(root)
ffmpeg_entry = tk.Entry(frame_ffmpeg, width=45, textvariable=ffmpeg_path_var)
ffmpeg_entry.pack(side="left")
tk.Button(frame_ffmpeg, text="Browse", command=browse_ffmpeg).pack(side="left", padx=5)
frame_ffmpeg.pack(pady=5)

tk.Label(root, text="YouTube URL:").pack(pady=5)
url_entry = tk.Entry(root, width=60)
url_entry.pack(pady=5)

format_var = tk.StringVar(value="mp3")
frame_format = tk.Frame(root)
tk.Radiobutton(frame_format, text="MP3", variable=format_var, value="mp3").pack(side="left", padx=10)
tk.Radiobutton(frame_format, text="MP4", variable=format_var, value="mp4").pack(side="left", padx=10)
frame_format.pack()

custom_name_var = tk.IntVar(value=0)
custom_name_check = tk.Checkbutton(root, text="Custom filename", variable=custom_name_var, command=toggle_custom_name)
custom_name_check.pack(pady=(10, 0))
custom_name_entry = tk.Entry(root, width=60, state="disabled")
custom_name_entry.pack()

custom_path_var = tk.IntVar(value=0)
custom_path_check = tk.Checkbutton(root, text="Custom output folder", variable=custom_path_var, command=toggle_custom_path)
custom_path_check.pack(pady=(10, 0))
frame_path = tk.Frame(root)
custom_path_entry = tk.Entry(frame_path, width=45, state="disabled")
custom_path_entry.pack(side="left")
browse_path_button = tk.Button(frame_path, text="Browse", state="disabled", command=browse_folder)
browse_path_button.pack(side="left", padx=5)
frame_path.pack()

cookies_var = tk.IntVar(value=0)
cookies_check = tk.Checkbutton(root, text="Use cookies file", variable=cookies_var, command=toggle_cookies)
cookies_check.pack(pady=(10, 0))
frame_cookies = tk.Frame(root)
cookies_entry = tk.Entry(frame_cookies, width=45, state="disabled")
cookies_entry.pack(side="left")
browse_cookies_button = tk.Button(frame_cookies, text="Browse", state="disabled", command=browse_cookies)
browse_cookies_button.pack(side="left", padx=5)
frame_cookies.pack()

download_button = tk.Button(root, text="Download", command=start_download)
download_button.pack(pady=15)

status_label = tk.Label(root, text="", fg="blue")
status_label.pack()

root.mainloop()