import tkinter as tk
from tkinter import ttk
import asyncio
import edge_tts
import threading
import ctypes
import tempfile
import os

VOICE = "en-US-AriaNeural"

import sys

def _resource_path(relative_path):
    """取得資源的絕對路徑（支援 PyInstaller 打包後的環境）"""
    if getattr(sys, 'frozen', False):
        base_path = sys._MEIPASS
    else:
        base_path = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_path, relative_path)


class EchoParrot:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("EchoParrot")
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.root.attributes("-alpha", 0.55)
        self.root.geometry("288x120+100+100")
        self.root.configure(bg="#2b2b2b")

        # 設定應用程式圖示
        icon_path = _resource_path("app.ico")
        if os.path.exists(icon_path):
            self.root.iconbitmap(icon_path)

        self.is_speaking = False
        self._stop_event = threading.Event()
        self._audio_file = None
        self._drag_data = {"x": 0, "y": 0}

        self._build_ui()
        self._setup_drag()

    def _build_ui(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TButton", font=("Segoe UI", 9),
                        padding=2, background="#555555", foreground="#e0e0e0")
        style.map("TButton",
                  background=[("active", "#666666"), ("disabled", "#3a3a3a")],
                  foreground=[("disabled", "#666666")])
        style.configure("TScale", background="#2b2b2b")

        # --- 標題列 ---
        title_frame = tk.Frame(self.root, bg="#1e1e1e", height=24)
        title_frame.pack(fill="x")
        title_frame.pack_propagate(False)

        tk.Label(title_frame, text="EchoParrot",
                 font=("Segoe UI", 8, "bold"),
                 bg="#1e1e1e", fg="#cccccc").pack(side="left", padx=6)

        close_btn = tk.Label(title_frame, text="✕", font=("Arial", 9, "bold"),
                             bg="#1e1e1e", fg="#888888", cursor="hand2")
        close_btn.pack(side="right", padx=6)
        close_btn.bind("<Button-1>", lambda e: self._on_close())
        close_btn.bind("<Enter>", lambda e: close_btn.config(fg="#ff5555"))
        close_btn.bind("<Leave>", lambda e: close_btn.config(fg="#888888"))

        # --- 控制列（放在頂部） ---
        ctrl_frame = tk.Frame(self.root, bg="#2b2b2b")
        ctrl_frame.pack(fill="x", padx=6, pady=(4, 0))

        self.play_btn = ttk.Button(ctrl_frame, text="▶ Play", width=8,
                                   command=self._speak)
        self.play_btn.pack(side="left")

        self.stop_btn = ttk.Button(ctrl_frame, text="⏹ Stop", width=8,
                                   command=self._stop_speaking)
        self.stop_btn.pack(side="left", padx=(3, 0))

        self.status_label = tk.Label(ctrl_frame, text="", font=("Segoe UI", 7),
                                     bg="#2b2b2b", fg="#999999")
        self.status_label.pack(side="right", padx=2)

        tk.Label(ctrl_frame, text="Spd", font=("Segoe UI", 7),
                 bg="#2b2b2b", fg="#888888").pack(side="left", padx=(8, 0))

        self.rate_var = tk.IntVar(value=0)
        rate_scale = ttk.Scale(ctrl_frame, from_=-50, to=50,
                               variable=self.rate_var, orient="horizontal",
                               length=60)
        rate_scale.pack(side="left", padx=(2, 0))

        # --- 文字輸入區 ---
        text_frame = tk.Frame(self.root, bg="#2b2b2b")
        text_frame.pack(fill="both", expand=True, padx=6, pady=(4, 6))

        self.text_box = tk.Text(text_frame, wrap="word",
                                font=("Segoe UI", 9),
                                bg="#3c3c3c", fg="white",
                                insertbackground="white",
                                relief="flat", bd=0, padx=6, pady=4)
        self.text_box.pack(fill="both", expand=True)
        self.text_box.insert("1.0", "Paste your text here...")
        self.text_box.config(fg="#888888")
        self.text_box.bind("<FocusIn>", self._on_focus_in)
        self.text_box.bind("<FocusOut>", self._on_focus_out)

    def _setup_drag(self):
        title = self.root.winfo_children()[0]
        for widget in [title] + title.winfo_children():
            if isinstance(widget, tk.Label) and widget.cget("text") == "✕":
                continue
            widget.bind("<ButtonPress-1>", self._on_drag_start)
            widget.bind("<B1-Motion>", self._on_drag_motion)

    def _on_drag_start(self, event):
        self._drag_data["x"] = event.x_root - self.root.winfo_x()
        self._drag_data["y"] = event.y_root - self.root.winfo_y()

    def _on_drag_motion(self, event):
        x = event.x_root - self._drag_data["x"]
        y = event.y_root - self._drag_data["y"]
        self.root.geometry(f"+{x}+{y}")

    def _on_focus_in(self, event):
        if self.text_box.get("1.0", "end-1c") == "Paste your text here...":
            self.text_box.delete("1.0", "end")
            self.text_box.config(fg="white")

    def _on_focus_out(self, event):
        if not self.text_box.get("1.0", "end-1c").strip():
            self.text_box.insert("1.0", "Paste your text here...")
            self.text_box.config(fg="#888888")

    def _speak(self):
        text = self.text_box.get("1.0", "end-1c").strip()
        if not text or text == "Paste your text here...":
            return
        if self.is_speaking:
            return

        self.is_speaking = True
        self._stop_event.clear()
        self.play_btn.config(state="disabled")
        self.status_label.config(text="Generating...")

        def run():
            tmp_path = None
            try:
                rate_val = self.rate_var.get()
                rate_str = f"+{rate_val}%" if rate_val >= 0 else f"{rate_val}%"

                communicate = edge_tts.Communicate(text, VOICE, rate=rate_str)
                tmp_fd, tmp_path = tempfile.mkstemp(suffix=".mp3")
                os.close(tmp_fd)

                asyncio.run(communicate.save(tmp_path))

                if self._stop_event.is_set():
                    return

                self._audio_file = tmp_path
                self.root.after(0, lambda: self.status_label.config(text="Playing..."))

                self._mci_play(tmp_path)

            except Exception:
                self.root.after(0, lambda: self.status_label.config(
                    text="Error", fg="#ef5350"))
            finally:
                self.is_speaking = False
                self.root.after(0, self._reset_ui)
                if tmp_path and os.path.exists(tmp_path):
                    try:
                        os.remove(tmp_path)
                    except OSError:
                        pass

        threading.Thread(target=run, daemon=True).start()

    def _mci_play(self, filepath):
        winmm = ctypes.windll.winmm
        mci = winmm.mciSendStringW
        buf = ctypes.create_unicode_buffer(256)

        safe_path = filepath.replace("\\", "\\\\")
        mci(f'open "{safe_path}" type mpegvideo alias tts_audio', None, 0, 0)
        mci("play tts_audio", None, 0, 0)

        # 輪詢播放狀態，讓 stop 可以隨時中斷
        import time
        while not self._stop_event.is_set():
            mci("status tts_audio mode", buf, 255, 0)
            mode = buf.value.strip().lower()
            if mode != "playing":
                break
            time.sleep(0.1)

        mci("stop tts_audio", None, 0, 0)
        mci("close tts_audio", None, 0, 0)

    def _stop_speaking(self):
        self._stop_event.set()
        self.is_speaking = False
        self._reset_ui()

    def _reset_ui(self):
        self.play_btn.config(state="normal")
        self.status_label.config(text="", fg="#999999")

    def _on_close(self):
        self._stop_speaking()
        self.root.destroy()

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    app = EchoParrot()
    app.run()
