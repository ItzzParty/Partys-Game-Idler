import os
import sys
import time
import webbrowser
import tkinter as tk
from tkinter import messagebox, filedialog
import winsound
import psutil
from PIL import Image, ImageTk, ImageSequence

def resource_path(relative_path):
    """ Get absolute path to resource, works for dev and for PyInstaller """
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

class SteamIdlerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Party's Game Idler")
        self.root.geometry("420x420")
        self.root.resizable(False, False)

        self.is_idling = False
        self.start_time = 0
        self.last_played_hour = 0
        self.custom_sound_path = None
        self.custom_gif_path = None
        self.frames = []
        self.current_frame = 0
        self.bg_image_on_canvas = None

        # --- LOAD SAVED CONFIGURATIONS ---
        if os.path.exists("settings.txt"):
            try:
                with open("settings.txt", "r") as f:
                    self.custom_sound_path = f.read().strip()
            except:
                pass

        if os.path.exists("gif_setting.txt"):
            try:
                with open("gif_setting.txt", "r") as f:
                    self.custom_gif_path = f.read().strip()
            except:
                pass

        # --- CANVAS SETUP ---
        self.canvas = tk.Canvas(root, width=420, height=420, bd=0, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

        # --- FLOATING OUTLINED TEXT OVER CANVAS ---
        # 4-way black background stamping to build a sharp outline border
        self.canvas.create_text(212, 45, text="PARTY'S IDLER", font=("Helvetica", 20, "bold"), fill="black")
        self.canvas.create_text(208, 45, text="PARTY'S IDLER", font=("Helvetica", 20, "bold"), fill="black")
        self.canvas.create_text(210, 47, text="PARTY'S IDLER", font=("Helvetica", 20, "bold"), fill="black")
        self.canvas.create_text(210, 43, text="PARTY'S IDLER", font=("Helvetica", 20, "bold"), fill="black")
        # Crisp front main text layer
        self.canvas.create_text(210, 45, text="PARTY'S IDLER", font=("Helvetica", 20, "bold"), fill="#66c0f4")
        
        sub_msg = "Paste Game AppID or Steam Store Link:"
        # 4-way sharp outline border for subheadline message
        self.canvas.create_text(211, 85, text=sub_msg, font=("Helvetica", 10, "bold"), fill="black")
        self.canvas.create_text(209, 85, text=sub_msg, font=("Helvetica", 10, "bold"), fill="black")
        self.canvas.create_text(210, 86, text=sub_msg, font=("Helvetica", 10, "bold"), fill="black")
        self.canvas.create_text(210, 84, text=sub_msg, font=("Helvetica", 10, "bold"), fill="black")
        # Crisp front main subheadline layer
        self.canvas.create_text(210, 85, text=sub_msg, font=("Helvetica", 10, "bold"), fill="#e1e1e1")

        self.appid_entry = tk.Entry(root, font=("Helvetica", 11), width=30, justify="center", bg="#2a475e", fg="white", bd=0)
        self.canvas.create_window(210, 115, window=self.appid_entry)
        
        default_val = "2495100"
        if os.path.exists("last_game.txt"):
            try:
                with open("last_game.txt", "r") as h:
                    saved_val = h.read().strip()
                    if saved_val: default_val = saved_val
            except: pass
        self.appid_entry.insert(0, default_val)

        self.canvas.create_text(211, 161, text="Status: Ready", font=("Helvetica", 12, "bold"), fill="black")
        self.status_text_id = self.canvas.create_text(210, 160, text="Status: Ready", font=("Helvetica", 12, "bold"), fill="#a3a3a3")

        self.timer_shadow_id = self.canvas.create_text(211, 201, text="Time Idled: 00h : 00m : 00s", font=("Courier New", 14, "bold"), fill="black")
        self.timer_text_id = self.canvas.create_text(210, 200, text="Time Idled: 00h : 00m : 00s", font=("Courier New", 14, "bold"), fill="#5c7e10")

        self.btn = tk.Button(root, text="START IDLING", font=("Helvetica", 12, "bold"), bg="#5c7e10", fg="white", width=18, bd=0, pady=5, command=self.toggle_idler)
        self.canvas.create_window(210, 235, window=self.btn)

        # Clean single settings button layout with clean text marker replacement
        settings_btn = tk.Button(root, text="SETTINGS", font=("Helvetica", 8, "bold"), bg="#2a475e", fg="#66c0f4", bd=0, padx=10, pady=4, command=self.open_settings_menu)
        self.canvas.create_window(65, 395, window=settings_btn)

        self.canvas.create_text(391, 396, text="v3.5.0", font=("Helvetica", 9), fill="black")
        self.canvas.create_text(390, 395, text="v3.5.0", font=("Helvetica", 9), fill="#4f748d")

        self.load_and_setup_gif()

    def load_and_setup_gif(self):
        self.frames = []
        target_gif = self.custom_gif_path if (self.custom_gif_path and os.path.exists(self.custom_gif_path)) else resource_path("background.gif")
        
        if os.path.exists(target_gif):
            try:
                pil_img = Image.open(target_gif)
                for frame in ImageSequence.Iterator(pil_img):
                    resized_frame = frame.convert("RGBA").resize((420, 420), Image.Resampling.LANCZOS)
                    self.frames.append(ImageTk.PhotoImage(resized_frame))
            except Exception as e:
                print(f"Error loading GIF: {e}")
            
            self.current_frame = 0
            if self.frames:
                if self.bg_image_on_canvas is None:
                    self.bg_image_on_canvas = self.canvas.create_image(0, 0, anchor="nw", image=self.frames[0])
                    self.canvas.tag_lower(self.bg_image_on_canvas)
                else:
                    self.canvas.itemconfig(self.bg_image_on_canvas, image=self.frames[0])
                
                self.animate_gif()
        else:
            self.canvas.configure(bg="#1b2838")

    def animate_gif(self):
        if self.frames:
            self.current_frame = (self.current_frame + 1) % len(self.frames)
            self.canvas.itemconfig(self.bg_image_on_canvas, image=self.frames[self.current_frame])
            self.root.after(100, self.animate_gif)

    def open_settings_menu(self):
        settings_win = tk.Toplevel(self.root)
        settings_win.title("Idler Settings")
        settings_win.geometry("260x220")
        settings_win.resizable(False, False)
        settings_win.configure(bg="#1b2838")
        
        settings_win.transient(self.root)
        settings_win.grab_set()

        tk.Label(settings_win, text="CONFIGURATION MENU", font=("Helvetica", 11, "bold"), fg="#66c0f4", bg="#1b2838").pack(pady=15)

        tk.Button(settings_win, text="TEST SOUND CLIP", font=("Helvetica", 9, "bold"), bg="#2a475e", fg="white", width=22, bd=0, pady=4, command=self.test_sound_clip).pack(pady=6)
        tk.Button(settings_win, text="CHOOSE SOUND CLIP", font=("Helvetica", 9, "bold"), bg="#2a475e", fg="white", width=22, bd=0, pady=4, command=self.browse_sound_clip).pack(pady=6)
        tk.Button(settings_win, text="CHOOSE GIF BACKDROP", font=("Helvetica", 9, "bold"), bg="#2a475e", fg="white", width=22, bd=0, pady=4, command=self.browse_gif_background).pack(pady=6)

        tk.Button(settings_win, text="CLOSE", font=("Helvetica", 8, "bold"), bg="#b03a2e", fg="white", width=8, bd=0, pady=2, command=settings_win.destroy).pack(pady=12)

    def browse_gif_background(self):
        path = filedialog.askopenfilename(filetypes=[("GIF files", "*.gif")])
        if path:
            self.custom_gif_path = path
            with open("gif_setting.txt", "w") as f:
                f.write(path)
            messagebox.showinfo("Success", "GIF background saved!")
            self.load_and_setup_gif()

    def browse_sound_clip(self):
        path = filedialog.askopenfilename(filetypes=[("WAV files", "*.wav")])
        if path:
            self.custom_sound_path = path
            with open("settings.txt", "w") as f:
                f.write(path)
            messagebox.showinfo("Success", "Sound clip saved!")

    def test_sound_clip(self):
        target = self.custom_sound_path if self.custom_sound_path else resource_path("hourly_alert.wav")
        if os.path.exists(target):
            winsound.PlaySound(target, winsound.SND_FILENAME | winsound.SND_ASYNC)

    def toggle_idler(self):
        if not self.is_idling:
            appid = self.appid_entry.get().strip()
            with open("last_game.txt", "w") as h:
                h.write(appid)
            webbrowser.open(f"steam://run/{appid}")
            self.is_idling = True
            self.start_time = time.time()
            self.btn.config(text="STOP IDLING", bg="#b03a2e")
            self.canvas.itemconfig(self.status_text_id, text="Status: Idling...", fill="#66c0f4")
            self.update_timer()
        else:
            self.stop_idling_logic()

    def stop_idling_logic(self):
        self.is_idling = False
        self.start_time = 0
        self.last_played_hour = 0
        self.canvas.itemconfig(self.timer_text_id, text="Time Idled: 00h : 00m : 00s")
        self.canvas.itemconfig(self.timer_shadow_id, text="Time Idled: 00h : 00m : 00s")
        self.btn.config(text="START IDLING", bg="#5c7e10")
        self.canvas.itemconfig(self.status_text_id, text="Status: Ready", fill="#a3a3a3")
        
        for proc in psutil.process_iter(['name']):
            try:
                if proc.info['name'] and "spacewar" in proc.info['name'].lower():
                    proc.terminate()
            except:
                pass

    def update_timer(self):
        if self.is_idling:
            elapsed = int(time.time() - self.start_time)
            hours = elapsed // 3600
            if hours > self.last_played_hour:
                self.last_played_hour = hours
                self.test_sound_clip()
            time_str = f"Time Idled: {elapsed // 3600:02d}h : {(elapsed % 3600)//60:02d}m : {elapsed % 60:02d}s"
            self.canvas.itemconfig(self.timer_text_id, text=time_str)
            self.canvas.itemconfig(self.timer_shadow_id, text=time_str)
            self.root.after(1000, self.update_timer)

if __name__ == "__main__":
    root = tk.Tk()
    app = SteamIdlerGUI(root)
    root.mainloop()