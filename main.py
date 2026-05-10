import tkinter as tk
from color_engine import ColorEngine
from ui import ColorPickerApp

def run():
    """
    Starts the Color Blind Accessibility System.
    The engine automatically pulls 140+ colors from the standard 
    CSS3 database, removing the need for local data files.
    """
    
    # 1. Initialize the engine (Logic layer)
    # No file paths required!
    color_engine = ColorEngine()

    # 2. Create the GUI environment
    root = tk.Tk()
    root.geometry("1100x700")  # Set a nice default window size
    
    # 3. Inject engine into UI
    app = ColorPickerApp(root, color_engine)
    
    # 4. Start the event loop
    root.mainloop()

if __name__ == "__main__":
    run()



# import os
# import tkinter as tk
# from color_engine import ColorEngine
# from ui import ColorPickerApp

# def run():
#     # # 1. Establish data relative paths accurately
#     # current_dir = os.path.dirname(os.path.abspath(__file__))
#     # json_path = os.path.join(current_dir, "assets", "colors.json")
    
#     # 2. Run system setup & startup check
#     try:
#         color_engine = ColorEngine()
#         # color_engine = ColorEngine(json_filepath=json_path)
#     except FileNotFoundError as err:
#         print(f"Error parsing database files during deployment launch: \n{err}")
#         return

#     # 3. Create interface layer
#     root = tk.Tk()
#     app = ColorPickerApp(root, color_engine)
#     root.mainloop()

# if __name__ == "__main__":
#     run()