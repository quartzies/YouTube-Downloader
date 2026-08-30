import tkinter as tk
from tkinter import messagebox, filedialog
import subprocess
import os
import json
import threading
from datetime import datetime

CONFIG_FILE = "config.json"

DEFAULT_CONFIG = {
    "ytdlp_path": r"C:\ffmpeg\bin\yt-dlp.exe",
    "ffmpeg_path": r"C:\ffmpeg\bin",
    "output_folder_enabled": False,
    "output_folder_path": "",
    "save_details_enabled": False,
}

DEFAULT_OUTPUT_DIR = os.path.expanduser(r"~\Downloads\YouTube")
os.makedirs(DEFAULT_OUTPUT_DIR, exist_ok=True)


def load_config():
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r") as f:
                data = json.load(f)
            merged = DEFAULT_CONFIG.copy()
            merged.update(data)
            return merged
        except (json.JSONDecodeError, OSError):
            return DEFAULT_CONFIG.copy()
    return DEFAULT_CONFIG.copy()


def save_config(*args):
    config = {
        "ytdlp_path": ytdlp_path_var.get().strip(),
        "ffmpeg_path": ffmpeg_path_var.get().strip(),
        "output_folder_enabled": bool(custom_path_var.get()),
        "output_folder_path": custom_path_entry.get().strip(),
        "save_details_enabled": bool(save_details_var.get()),
    }
    try:
        with open(CONFIG_FILE, "w") as f:
            json.dump(config, f, indent=2)
    except OSError:
        pass


config = load_config()


def safe_filename(name, ext):
    invalid_chars = '<>:"/\\|?*'
    for ch in invalid_chars:
        name = name.replace(ch, '')
    if not name.lower().endswith(f'.{ext}'):
        name += f'.{ext}'
    return name


def format_upload_date(raw_date):
    try:
        return datetime.strptime(raw_date, "%Y%m%d").strftime("%b %d, %Y")
    except (TypeError, ValueError):
        return raw_date or "Unknown"


def write_details_file(final_video_path, use_cookies, cookies_path):
    base, _ = os.path.splitext(final_video_path)
    info_json_path = base + ".info.json"
    txt_path = base + ".txt"

    if not os.path.exists(info_json_path):
        return

    try:
        with open(info_json_path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, json.JSONDecodeError):
        return

    title = data.get("title", "")
    webpage_url = data.get("webpage_url", "")
    upload_date = format_upload_date(data.get("upload_date"))
    description = data.get("description", "")

    content = (
        f"Video URL: {webpage_url}\n"
        f"Video name: {title}\n"
        f"Upload date: {upload_date}\n"
        f"Description:\n\n"
        f"{description}"
    )

    try:
        with open(txt_path, "w", encoding="utf-8") as f:
            f.write(content)
    except OSError:
        pass

    try:
        os.remove(info_json_path)
    except OSError:
        pass


def run_download(ytdlp_exe, ffmpeg_dir, url, format_choice, use_custom_path, custom_path,
                  use_cookies, cookies_path, save_details):
    output_dir = custom_path if use_custom_path else DEFAULT_OUTPUT_DIR
    os.makedirs(output_dir, exist_ok=True)

    output_template = os.path.join(output_dir, "%(title)s.%(ext)s")

    cmd = [ytdlp_exe, "--ffmpeg-location", ffmpeg_dir, "--js-runtimes", "node", "--no-warnings"]

    if use_cookies and cookies_path.strip():
        cmd += ["--cookies", cookies_path.strip()]

    if format_choice == "mp3":
        cmd += ["-f", "bestaudio", "--extract-audio", "--audio-format", "mp3"]
    else:
        cmd += ["-f", "bestvideo+bestaudio", "--merge-output-format", "mp4"]

    cmd += ["--output", output_template]

    if save_details:
        cmd += ["--write-info-json"]

    cmd += ["--print", "after_move:filepath", url]

    try:
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)

        if save_details:
            lines = [line.strip() for line in result.stdout.splitlines() if line.strip()]
            if lines:
                final_video_path = lines[-1]
                write_details_file(final_video_path, use_cookies, cookies_path)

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
    use_custom_path = bool(custom_path_var.get())
    custom_path = custom_path_entry.get().strip()
    use_cookies = bool(cookies_var.get())
    cookies_path = cookies_entry.get().strip()
    save_details = bool(save_details_var.get())

    if use_custom_path and not os.path.isdir(custom_path):
        messagebox.showerror("Error", "Custom output path is invalid.")
        return

    if use_cookies and not os.path.isfile(cookies_path):
        messagebox.showerror("Error", "Cookies file path is invalid.")
        return

    save_config()

    download_button.config(state="disabled")
    status_label.config(text="Downloading...")

    threading.Thread(target=run_download, args=(
        ytdlp_exe, ffmpeg_dir, url, format_choice, use_custom_path, custom_path,
        use_cookies, cookies_path, save_details
    ), daemon=True).start()


def toggle_custom_path():
    state = "normal" if custom_path_var.get() else "disabled"
    custom_path_entry.config(state=state)
    browse_path_button.config(state=state)
    save_config()


def toggle_cookies():
    state = "normal" if cookies_var.get() else "disabled"
    cookies_entry.config(state=state)
    browse_cookies_button.config(state=state)


def toggle_save_details():
    save_config()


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
        save_config()


def browse_cookies():
    file_selected = filedialog.askopenfilename(filetypes=[("Cookies file", "*.txt"), ("All files", "*.*")])
    if file_selected:
        cookies_entry.delete(0, tk.END)
        cookies_entry.insert(0, file_selected)


root = tk.Tk()
root.title("YouTube Downloader")
root.geometry("480x580")
root.resizable(False, False)

ytdlp_path_var = tk.StringVar(value=config["ytdlp_path"])
ytdlp_path_var.trace_add("write", save_config)

tk.Label(root, text="yt-dlp Path:").pack(pady=(10, 0))
frame_ytdlp = tk.Frame(root)
ytdlp_entry = tk.Entry(frame_ytdlp, width=45, textvariable=ytdlp_path_var)
ytdlp_entry.pack(side="left")
tk.Button(frame_ytdlp, text="Browse", command=browse_ytdlp).pack(side="left", padx=5)
frame_ytdlp.pack(pady=5)

ffmpeg_path_var = tk.StringVar(value=config["ffmpeg_path"])
ffmpeg_path_var.trace_add("write", save_config)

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

custom_path_var = tk.IntVar(value=1 if config["output_folder_enabled"] else 0)
custom_path_check = tk.Checkbutton(root, text="Custom output folder", variable=custom_path_var, command=toggle_custom_path)
custom_path_check.pack(pady=(10, 0))
frame_path = tk.Frame(root)
custom_path_entry = tk.Entry(frame_path, width=45)
custom_path_entry.insert(0, config["output_folder_path"])
custom_path_entry.pack(side="left")
browse_path_button = tk.Button(frame_path, text="Browse", command=browse_folder)
browse_path_button.pack(side="left", padx=5)
frame_path.pack()

if not config["output_folder_enabled"]:
    custom_path_entry.config(state="disabled")
    browse_path_button.config(state="disabled")

cookies_var = tk.IntVar(value=0)
cookies_check = tk.Checkbutton(root, text="Use cookies file", variable=cookies_var, command=toggle_cookies)
cookies_check.pack(pady=(10, 0))
frame_cookies = tk.Frame(root)
cookies_entry = tk.Entry(frame_cookies, width=45, state="disabled")
cookies_entry.pack(side="left")
browse_cookies_button = tk.Button(frame_cookies, text="Browse", state="disabled", command=browse_cookies)
browse_cookies_button.pack(side="left", padx=5)
frame_cookies.pack()

save_details_var = tk.IntVar(value=1 if config["save_details_enabled"] else 0)
save_details_check = tk.Checkbutton(root, text="Save details",
                                     variable=save_details_var, command=toggle_save_details)
save_details_check.pack(pady=(10, 0))

download_button = tk.Button(root, text="Download", command=start_download)
download_button.pack(pady=15)

status_label = tk.Label(root, text="", fg="blue")
status_label.pack()

root.mainloop()