import tkinter as tk
from tkinter import filedialog
from PIL import Image, ImageTk
import pyttsx3
import threading

class ColorPickerApp:
    def __init__(self, root, color_engine):
        self.root = root
        self.root.title("Accessibility Color Picker Pro")
        self.engine = color_engine
        
        # --- UI LAYOUT ---
        control_frame = tk.Frame(root, bg="#f0f0f0")
        control_frame.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=10)
        
        self.btn_load = tk.Button(control_frame, text="Load Image", command=self.load_image, font=("Arial", 10, "bold"))
        self.btn_load.pack(fill=tk.X, pady=5)
        
        # Magnifier
        tk.Label(control_frame, text="Pixel Inspection (50x50)").pack(pady=5)
        self.mag_canvas = tk.Canvas(control_frame, width=100, height=100, bg="white", relief=tk.SUNKEN, bd=2)
        self.mag_canvas.pack(pady=5)
        
        # History
        tk.Label(control_frame, text="History (Click to Hear):").pack(pady=5)
        self.history_listbox = tk.Listbox(control_frame, width=30, height=12)
        self.history_listbox.pack(fill=tk.BOTH, expand=True, pady=5)
        tk.Button(control_frame, text="Clear History", command=self.clear_history).pack(fill=tk.X)
        
        # Main Canvas
        self.canvas = tk.Canvas(root, bg="#ECEFF1", relief=tk.RIDGE, bd=2)
        self.canvas.pack(side=tk.RIGHT, padx=10, pady=10, expand=True, fill=tk.BOTH)
        
        self.tooltip = tk.Label(root, justify=tk.LEFT, bg="#1C2833", fg="white", 
                               padx=5, pady=5, font=("Courier New", 10, "bold"), relief=tk.SOLID, bd=1)
        
        # Bindings
        self.canvas.bind("<Motion>", self.get_color_data)
        self.canvas.bind("<Button-1>", self.save_to_history)
        self.canvas.bind("<Leave>", lambda e: self.tooltip.place_forget())

    def _speak_now(self, text):
        """Spawns a temporary TTS instance to guarantee speech even if clicked rapidly."""
        try:
            engine = pyttsx3.init()
            engine.setProperty('rate', 190)
            engine.say(text)
            engine.runAndWait()
            engine.stop()
        except Exception as e:
            print(f"TTS Error: {e}")

    def update_magnifier(self, orig_x, orig_y):
        try:
            box = (orig_x - 25, orig_y - 25, orig_x + 25, orig_y + 25)
            cropped = self.original_img.crop(box).resize((100, 100), Image.NEAREST)
            self.mag_img = ImageTk.PhotoImage(cropped)
            self.mag_canvas.delete("all")
            self.mag_canvas.create_image(0, 0, image=self.mag_img, anchor=tk.NW)
        except: pass

    def load_image(self):
        filepath = filedialog.askopenfilename(filetypes=[("Image Files", "*.png;*.jpg;*.jpeg;*.webp")])
        if filepath:
            self.original_img = Image.open(filepath).convert("RGB")
            display_thumb = self.original_img.copy()
            display_thumb.thumbnail((800, 600))
            self.thumb_img = display_thumb 
            
            self.scale_x = self.original_img.width / self.thumb_img.width
            self.scale_y = self.original_img.height / self.thumb_img.height
            
            self.tk_photo = ImageTk.PhotoImage(self.thumb_img)
            self.canvas.config(width=self.thumb_img.width, height=self.thumb_img.height)
            self.canvas.create_image(0, 0, image=self.tk_photo, anchor=tk.NW)

    def get_color_data(self, event):
        if hasattr(self, 'original_img') and 0 <= event.x < self.thumb_img.width and 0 <= event.y < self.thumb_img.height:
            mx, my = int(event.x * self.scale_x), int(event.y * self.scale_y)
            rgb = self.original_img.getpixel((mx, my))
            
            self.update_magnifier(mx, my)
            
            hex_str = '#{:02x}{:02x}{:02x}'.format(rgb[0], rgb[1], rgb[2]).upper()
            c, m, y, k = self.engine.rgb_to_cmyk(*rgb)
            color_name = self.engine.get_closest_color(rgb)
            
            output = f"NAME: {color_name}\nHEX: {hex_str}\nRGB: {rgb}\nCMYK: {c}%,{m}%,{y}%,{k}%"
            self.tooltip.config(text=output)
            self.tooltip.place(x=event.x + 20, y=event.y + 20)

    def save_to_history(self, event):
        if hasattr(self, 'original_img'):
            mx, my = int(event.x * self.scale_x), int(event.y * self.scale_y)
            rgb = self.original_img.getpixel((mx, my))
            color_name = self.engine.get_closest_color(rgb)
            hex_str = '#{:02x}{:02x}{:02x}'.format(rgb[0], rgb[1], rgb[2]).upper()
            
            # Save history
            self.history_listbox.insert(0, f"{color_name} | {hex_str}")
            
            # TRIGGER SPEECH (Fire-and-forget thread)
            threading.Thread(target=self._speak_now, args=(color_name,), daemon=True).start()

    def clear_history(self):
        self.history_listbox.delete(0, tk.END)

# import tkinter as tk
# from tkinter import filedialog
# from PIL import Image, ImageTk
# import pyttsx3
# import threading
# import queue

# class ColorPickerApp:
#     def __init__(self, root, color_engine):
#         self.root = root
#         self.root.title("Accessibility Color Picker Pro")
#         self.engine = color_engine
#         self.last_spoken_color = None
        
#         # Threading for Speech
#         self.speech_queue = queue.Queue()
#         threading.Thread(target=self._speech_worker, daemon=True).start()
        
#         # --- UI LAYOUT: LEFT SIDEBAR (CONTROLS & INSPECTION) ---
#         control_frame = tk.Frame(root, bg="#f0f0f0")
#         control_frame.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=10)
        
#         self.btn_load = tk.Button(control_frame, text="Load Image", command=self.load_image, font=("Arial", 10, "bold"))
#         self.btn_load.pack(fill=tk.X, pady=5)
        
#         # Magnifier Box
#         tk.Label(control_frame, text="Pixel Inspection (50x50)").pack(pady=5)
#         self.mag_canvas = tk.Canvas(control_frame, width=100, height=100, bg="white", relief=tk.SUNKEN, bd=2)
#         self.mag_canvas.pack(pady=5)
        
#         # History
#         tk.Label(control_frame, text="Color History:").pack(pady=5)
#         self.history_listbox = tk.Listbox(control_frame, width=30, height=12)
#         self.history_listbox.pack(fill=tk.BOTH, expand=True, pady=5)
#         tk.Button(control_frame, text="Clear History", command=self.clear_history).pack(fill=tk.X)
        
#         # --- RIGHT SIDEBAR (MAIN DISPLAY) ---
#         self.canvas = tk.Canvas(root, bg="#ECEFF1", relief=tk.RIDGE, bd=2)
#         self.canvas.pack(side=tk.RIGHT, padx=10, pady=10, expand=True, fill=tk.BOTH)
        
#         self.tooltip = tk.Label(root, justify=tk.LEFT, bg="#1C2833", fg="white", 
#                                padx=5, pady=5, font=("Courier New", 10, "bold"), relief=tk.SOLID, bd=1)
        
#         # Bindings
#         self.canvas.bind("<Motion>", self.get_color_data)
#         self.canvas.bind("<Button-1>", self.save_to_history)
#         self.canvas.bind("<Leave>", lambda e: self.tooltip.place_forget())

#     def _speech_worker(self):
#         tts_engine = pyttsx3.init()
#         while True:
#             text = self.speech_queue.get()
#             # If a new request came in, clear the engine status
#             # to make sure it's ready to talk again immediately
#             tts_engine.say(text)
#             tts_engine.runAndWait()
#             self.speech_queue.task_done()

#     # def _speech_worker(self):
#     #     tts_engine = pyttsx3.init()
#     #     # Setting a fast rate makes the feedback feel more "instant"
#     #     tts_engine.setProperty('rate', 170) 
        
#     #     while True:
#     #         text = self.speech_queue.get()
#     #         if text:
#     #             # IMPORTANT: 'start' followed by 'iterate' allows 
#     #             # for interruption or faster sequential speech
#     #             tts_engine.say(text)
#     #             tts_engine.runAndWait() 
#     #         self.speech_queue.task_done()

#     # def _speech_worker(self):
#     #     tts_engine = pyttsx3.init()
#     #     while True:
#     #         text = self.speech_queue.get()
#     #         if text:
#     #             tts_engine.say(text)
#     #             tts_engine.runAndWait()
#     #         self.speech_queue.task_done()

#     def update_magnifier(self, orig_x, orig_y):
#         try:
#             box = (orig_x - 25, orig_y - 25, orig_x + 25, orig_y + 25)
#             cropped = self.original_img.crop(box).resize((100, 100), Image.NEAREST)
#             self.mag_img = ImageTk.PhotoImage(cropped)
#             self.mag_canvas.delete("all")
#             self.mag_canvas.create_image(0, 0, image=self.mag_img, anchor=tk.NW)
#         except: pass

#     def load_image(self):
#         filepath = filedialog.askopenfilename(filetypes=[("Image Files", "*.png;*.jpg;*.jpeg;*.webp")])
#         if filepath:
#             self.original_img = Image.open(filepath).convert("RGB")
#             display_thumb = self.original_img.copy()
#             display_thumb.thumbnail((800, 600))
#             self.thumb_img = display_thumb 
            
#             self.scale_x = self.original_img.width / self.thumb_img.width
#             self.scale_y = self.original_img.height / self.thumb_img.height
            
#             self.tk_photo = ImageTk.PhotoImage(self.thumb_img)
#             self.canvas.config(width=self.thumb_img.width, height=self.thumb_img.height)
#             self.canvas.create_image(0, 0, image=self.tk_photo, anchor=tk.NW)

#     def get_color_data(self, event):
#         if hasattr(self, 'original_img') and 0 <= event.x < self.thumb_img.width and 0 <= event.y < self.thumb_img.height:
#             mx, my = int(event.x * self.scale_x), int(event.y * self.scale_y)
#             rgb = self.original_img.getpixel((mx, my))
            
#             self.update_magnifier(mx, my)
            
#             hex_str = '#{:02x}{:02x}{:02x}'.format(rgb[0], rgb[1], rgb[2]).upper()
#             c, m, y, k = self.engine.rgb_to_cmyk(*rgb)
#             color_name = self.engine.get_closest_color(rgb)
            
#             output = f"NAME: {color_name}\nHEX: {hex_str}\nRGB: {rgb}\nCMYK: {c}%,{m}%,{y}%,{k}%"
#             self.tooltip.config(text=output)
#             self.tooltip.place(x=event.x + 20, y=event.y + 20)
            

#     # def get_color_data(self, event):
#     #     if hasattr(self, 'original_img') and 0 <= event.x < self.thumb_img.width and 0 <= event.y < self.thumb_img.height:
#     #         mx, my = int(event.x * self.scale_x), int(event.y * self.scale_y)
#     #         rgb = self.original_img.getpixel((mx, my))
            
#     #         self.update_magnifier(mx, my)
            
#     #         hex_str = '#{:02x}{:02x}{:02x}'.format(rgb[0], rgb[1], rgb[2]).upper()
#     #         c, m, y, k = self.engine.rgb_to_cmyk(*rgb)
#     #         color_name = self.engine.get_closest_color(rgb)
            
#     #         output = f"NAME: {color_name}\nHEX: {hex_str}\nRGB: {rgb}\nCMYK: {c}%,{m}%,{y}%,{k}%"
#     #         self.tooltip.config(text=output)
#     #         self.tooltip.place(x=event.x + 20, y=event.y + 20)
            
#     #         if self.last_spoken_color != color_name:
#     #             self.speech_queue.put(color_name)
#     #             self.last_spoken_color = color_name

#     def save_to_history(self, event):
#         if hasattr(self, 'original_img'):
#             # Calculate pixels
#             mx, my = int(event.x * self.scale_x), int(event.y * self.scale_y)
#             rgb = self.original_img.getpixel((mx, my))
            
#             # Identify
#             color_name = self.engine.get_closest_color(rgb)
#             hex_str = '#{:02x}{:02x}{:02x}'.format(rgb[0], rgb[1], rgb[2]).upper()
            
#             # History log update
#             self.history_listbox.insert(0, f"{color_name} | {hex_str}")
            
#             # FORCE Speech: Always put into the queue
#             # This doesn't care if the name was spoken 1 second ago.
#             self.speech_queue.put(color_name)
    
    
#     # def save_to_history(self, event):
#     #     if hasattr(self, 'original_img'):
#     #         mx, my = int(event.x * self.scale_x), int(event.y * self.scale_y)
#     #         rgb = self.original_img.getpixel((mx, my))
#     #         color_name = self.engine.get_closest_color(rgb)
#     #         hex_str = '#{:02x}{:02x}{:02x}'.format(rgb[0], rgb[1], rgb[2]).upper()
            
#     #         # Save to listbox
#     #         self.history_listbox.insert(0, f"{color_name} | {hex_str}")
            
#     #         # Trigger Speech on Click only
#     #         self.speech_queue.put(f"Selected color, {color_name}")

#     # def save_to_history(self, event):
#     #     if hasattr(self, 'original_img'):
#     #         mx, my = int(event.x * self.scale_x), int(event.y * self.scale_y)
#     #         rgb = self.original_img.getpixel((mx, my))
#     #         color_name = self.engine.get_closest_color(rgb)
#     #         self.history_listbox.insert(0, f"{color_name} | {rgb}")

#     def clear_history(self):
#         self.history_listbox.delete(0, tk.END)



# # import tkinter as tk
# # from tkinter import filedialog
# # from PIL import Image, ImageTk
# # import pyttsx3
# # import threading
# # import queue

# # class ColorPickerApp:
# #     def __init__(self, root, color_engine):
# #         self.root = root
# #         self.root.title("Color Picker Accessibility System")
# #         self.engine = color_engine
# #         self.last_spoken_color = None
        
# #         # --- THREAD-SAFE QUEUE SYSTEM ---
# #         self.speech_queue = queue.Queue()
# #         self.worker_thread = threading.Thread(target=self._speech_worker, daemon=True)
# #         self.worker_thread.start()
        
# #         # --- UI LAYOUT ---
# #         # Container frame to keep controls and history organized
# #         control_frame = tk.Frame(root)
# #         control_frame.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=10)
        
# #         # Controls
# #         self.btn_load = tk.Button(control_frame, text="Select Image File", command=self.load_image, font=("Arial", 11, "bold"))
# #         self.btn_load.pack(fill=tk.X, pady=10)
        
# #         tk.Label(control_frame, text="Selected History:").pack(anchor=tk.W)
# #         self.history_listbox = tk.Listbox(control_frame, width=30, height=15, font=("Courier New", 10))
# #         self.history_listbox.pack(fill=tk.BOTH, expand=True, pady=5)
        
# #         tk.Button(control_frame, text="Clear History", command=self.clear_history).pack(fill=tk.X)
        
# #         # Image Display Area (On the right)
# #         self.canvas = tk.Canvas(root, bg="#ECEFF1", relief=tk.RIDGE, bd=2)
# #         self.canvas.pack(side=tk.RIGHT, padx=10, pady=10)
        
# #         self.tooltip = tk.Label(root, justify=tk.LEFT, bg="#1C2833", fg="white", 
# #                                padx=8, pady=8, font=("Courier New", 11, "bold"), relief=tk.SOLID, bd=1)
        
# #         # --- BINDINGS ---
# #         self.canvas.bind("<Motion>", self.get_color_data)
# #         self.canvas.bind("<Leave>", lambda e: self.tooltip.place_forget())
# #         # Click event to save history
# #         self.canvas.bind("<Button-1>", self.save_to_history)
# #     # def __init__(self, root, color_engine):
# #     #     self.root = root
# #     #     self.root.title("Color Picker Accessibility System")
# #     #     self.engine = color_engine
# #     #     self.last_spoken_color = None # Tracks state to prevent repeat speech
        
# #     #     # --- THREAD-SAFE QUEUE SYSTEM ---
# #     #     self.speech_queue = queue.Queue()
# #     #     self.worker_thread = threading.Thread(target=self._speech_worker, daemon=True)
# #     #     self.worker_thread.start()
        
# #     #     # UI Construction
# #     #     self.btn_load = tk.Button(root, text="Select Image File", command=self.load_image, font=("Arial", 11, "bold"))
# #     #     self.btn_load.pack(pady=10)
        
# #     #     self.canvas = tk.Canvas(root, bg="#ECEFF1", relief=tk.RIDGE, bd=2)
# #     #     self.canvas.pack(padx=10, pady=10)
        
# #     #     self.tooltip = tk.Label(root, justify=tk.LEFT, bg="#1C2833", fg="white", 
# #     #                            padx=8, pady=8, font=("Courier New", 11, "bold"), relief=tk.SOLID, bd=1)
        
# #     #     # Binding
# #     #     self.canvas.bind("<Motion>", self.get_color_data)
# #     #     self.canvas.bind("<Leave>", lambda e: self.tooltip.place_forget())

# #     def _speech_worker(self):
# #         """Worker that listens to the queue and talks without blocking the UI."""
# #         tts_engine = pyttsx3.init()
# #         while True:
# #             text = self.speech_queue.get()
# #             if text:
# #                 tts_engine.say(text)
# #                 tts_engine.runAndWait()
# #             self.speech_queue.task_done()

# #     def load_image(self):
# #         filepath = filedialog.askopenfilename(filetypes=[("Image Files", "*.png;*.jpg;*.jpeg;*.webp")])
# #         if filepath:
# #             self.original_img = Image.open(filepath).convert("RGB")
            
# #             # Create proxy for high memory efficiency
# #             display_thumb = self.original_img.copy()
# #             display_thumb.thumbnail((800, 600))
# #             self.thumb_img = display_thumb 
            
# #             # Map factors
# #             self.scale_x = self.original_img.width / self.thumb_img.width
# #             self.scale_y = self.original_img.height / self.thumb_img.height
            
# #             self.tk_photo = ImageTk.PhotoImage(self.thumb_img)
# #             self.canvas.config(width=self.thumb_img.width, height=self.thumb_img.height)
# #             self.canvas.create_image(0, 0, image=self.tk_photo, anchor=tk.NW)

# #     def get_color_data(self, event):
# #         # 1. Bounds checking
# #         if hasattr(self, 'original_img') and 0 <= event.x < self.thumb_img.width and 0 <= event.y < self.thumb_img.height:
            
# #             # 2. Translate coordinates to full resolution
# #             mapped_x = min(int(event.x * self.scale_x), self.original_img.width - 1)
# #             mapped_y = min(int(event.y * self.scale_y), self.original_img.height - 1)
            
# #             # 3. Process color
# #             rgb = self.original_img.getpixel((mapped_x, mapped_y))
# #             hex_str = '#{:02x}{:02x}{:02x}'.format(rgb[0], rgb[1], rgb[2]).upper()
# #             c, m, y, k = self.engine.rgb_to_cmyk(*rgb)
# #             color_name = self.engine.get_closest_color(rgb)
            
# #             # 4. Update UI
# #             output = f" NAME: {color_name}\n HEX : {hex_str}\n RGB : {rgb}\n CMYK: {c}%,{m}%,{y}%,{k}%"
# #             self.tooltip.config(text=output)
# #             self.tooltip.place(x=event.x + 18, y=event.y + 18)
            
# #             # 5. Smart Speech Logic: Only speak if color is different and throttled
# #             if self.last_spoken_color != color_name:
# #                 self.speech_queue.put(color_name)
# #                 self.last_spoken_color = color_name
    
# #     def save_to_history(self, event):
# #         """Called when user clicks the left mouse button on an image."""
# #         if hasattr(self, 'original_img'):
# #             # Calculate coordinates exactly like in get_color_data
# #             mapped_x = min(int(event.x * self.scale_x), self.original_img.width - 1)
# #             mapped_y = min(int(event.y * self.scale_y), self.original_img.height - 1)
            
# #             rgb = self.original_img.getpixel((mapped_x, mapped_y))
# #             color_name = self.engine.get_closest_color(rgb)
# #             hex_str = '#{:02x}{:02x}{:02x}'.format(rgb[0], rgb[1], rgb[2]).upper()
            
# #             # Format the string for the history log
# #             entry = f"{hex_str} | {color_name}"
            
# #             # Add to top of listbox
# #             self.history_listbox.insert(0, entry)
            
# #             # OPTIONAL: Limit the history to only the last 10 items
# #             if self.history_listbox.size() > 10:
# #                 self.history_listbox.delete(10)

# #     def clear_history(self):
# #         """Clears all entries in the listbox."""
# #         self.history_listbox.delete(0, tk.END)

# # # import tkinter as tk
# # # from tkinter import filedialog
# # # from PIL import Image, ImageTk
# # # import pyttsx3
# # # import queue
# # # import threading

# # # class ColorPickerApp:
# # #     def __init__(self, root, color_engine):
# # #         self.root = root
# # #         self.root.title("Color Picker Accessibility System")
# # #         self.engine = color_engine
        
# # #         # Text to speech startup
# # #         self.tts = pyttsx3.init()
        
# # #         # Main GUI Construction
# # #         self.btn_load = tk.Button(root, text="Select Image File", command=self.load_image, font=("Arial", 11, "bold"))
# # #         self.btn_load.pack(pady=10)
        
# # #         self.canvas = tk.Canvas(root, bg="#ECEFF1", relief=tk.RIDGE, bd=2)
# # #         self.canvas.pack(padx=10, pady=10)
        
# # #         self.tooltip = tk.Label(root, justify=tk.LEFT, bg="#1C2833", fg="white", 
# # #                                padx=8, pady=8, font=("Courier New", 11, "bold"), relief=tk.SOLID, bd=1)
# # #         self.tooltip.place_override = False

# # #         self.canvas.bind("<Motion>", self.get_color_data)
# # #         self.canvas.bind("<Leave>", lambda e: self.tooltip.place_forget())

# # #     def load_image(self):
# # #         filepath = filedialog.askopenfilename(filetypes=[("Image Files", "*.png;*.jpg;*.jpeg;*.webp")])
# # #         if filepath:
# # #             self.original_img = Image.open(filepath).convert("RGB")
            
# # #             # Creating low memory usage proxy preview
# # #             display_thumb = self.original_img.copy()
# # #             display_thumb.thumbnail((800, 600))
# # #             self.thumb_img = display_thumb 
            
# # #             # Map parameters between layers
# # #             self.scale_x = self.original_img.width / self.thumb_img.width
# # #             self.scale_y = self.original_img.height / self.thumb_img.height
            
# # #             self.tk_photo = ImageTk.PhotoImage(self.thumb_img)
# # #             self.canvas.config(width=self.thumb_img.width, height=self.thumb_img.height)
# # #             self.canvas.create_image(0, 0, image=self.tk_photo, anchor=tk.NW)

# # #     def speak_color(self, name):
# # #         # Using a lock/threading system avoids OS frame lockouts
# # #         self.tts.say(name)
# # #         self.tts.runAndWait()

# # #     def get_color_data(self, event):
# # #         if hasattr(self, 'original_img') and 0 <= event.x < self.thumb_img.width and 0 <= event.y < self.thumb_img.height:
# # #             # High scale memory calculations mapping points backwards
# # #             mapped_x = min(int(event.x * self.scale_x), self.original_img.width - 1)
# # #             mapped_y = min(int(event.y * self.scale_y), self.original_img.height - 1)
            
# # #             rgb = self.original_img.getpixel((mapped_x, mapped_y))
# # #             hex_str = '#{:02x}{:02x}{:02x}'.format(rgb[0], rgb[1], rgb[2]).upper()
# # #             c, m, y, k = self.engine.rgb_to_cmyk(*rgb)
# # #             color_name = self.engine.get_closest_color(rgb)
            
# # #             output = f" NAME: {color_name}\n HEX : {hex_str}\n RGB : {rgb}\n CMYK: {c}%,{m}%,{y}%,{k}%"
# # #             self.tooltip.config(text=output)
            
# # #             # Adjust placement tooltip so it tracks perfectly with mouse pointer
# # #             self.tooltip.place(x=event.x + 18, y=event.y + 18)
            
# # #             if event.x % 60 == 0:
# # #                 threading.Thread(target=self.speak_color, args=(color_name,), daemon=True).start()