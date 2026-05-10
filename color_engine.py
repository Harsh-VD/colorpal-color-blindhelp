import numpy as np
from scipy.spatial import KDTree
import webcolors

class ColorEngine:
    def __init__(self):
        """
        Initializes the engine using CSS3 standard colors. 
        No external .json files required.
        """
        # 1. Retrieve the standard CSS3 color dictionary
        # CSS3_HEX_TO_NAMES returns hex codes like '#f0f8ff' and names like 'aliceblue'
        css3_map = webcolors.CSS3_HEX_TO_NAMES
        
        # 2. Build our internal structures for the KD-Tree
        self.colors_dict = {}
        for hex_code, name in css3_map.items():
            # Convert hex (e.g. #FF0000) to RGB tuple (255, 0, 0)
            rgb = webcolors.hex_to_rgb(hex_code)
            # Use Capitalized name (e.g., 'Aliceblue')
            self.colors_dict[name.capitalize()] = (rgb.red, rgb.green, rgb.blue)
        
        self.keys_list = list(self.colors_dict.keys())
        self.values_list = np.array(list(self.colors_dict.values()))
        
        # 3. Build the search structure (KDTree)
        self.color_tree = KDTree(self.values_list)

    def get_closest_color(self, target_rgb):
        """Uses spatial math to find the nearest match from 140+ CSS3 colors."""
        dist, index = self.color_tree.query(target_rgb)
        return self.keys_list[index]

    @staticmethod
    def rgb_to_cmyk(r, g, b):
        """Converts RGB to professional printing CMYK values."""
        if (r, g, b) == (0, 0, 0):
            return 0, 0, 0, 100
            
        rf, gf, bf = r / 255, g / 255, b / 255
        k = 1 - max(rf, gf, bf)
        c = (1 - rf - k) / (1 - k) if (1 - k) != 0 else 0
        m = (1 - gf - k) / (1 - k) if (1 - k) != 0 else 0
        y = (1 - bf - k) / (1 - k) if (1 - k) != 0 else 0
        return int(c * 100), int(m * 100), int(y * 100), int(k * 100)


# # import json
# # import os
# import webcolors
# import numpy as np
# from scipy.spatial import KDTree
# import colorblind # Add this to imports


# class ColorEngine:
#     def __init__(self, json_filepath):
#         # Handle file paths accurately
#         if not os.path.exists(json_filepath):
#             raise FileNotFoundError(f"Missing configuration at {json_filepath}")
            
#         # 1. Read static dataset
#         with open(json_filepath, "r") as f:
#             self.colors_dict = json.load(f)

#         # 2. Extract Data Structures
#         self.keys_list = list(self.colors_dict.keys())
#         values_list = np.array(list(self.colors_dict.values()))
        
#         # 3. Cache structural math indices for computational scale
#         self.color_tree = KDTree(values_list)

#     def get_closest_color(self, target_rgb):
#         """Perform computational geometry to return human names rapidly."""
#         dist, index = self.color_tree.query(target_rgb)
#         return self.keys_list[index]

#     # def apply_simulation(self, img, mode="deuteranopia"):
#     #     """
#     #     Modes: 'protanopia', 'deuteranopia', 'tritanopia', 'achromatopsia'
#     #     """
#     #     img_np = np.array(img)
#     #     # Apply transformation based on selected type
#     #     simulated = colorblind.simulate_colorblindness(img_np, mode)
#     #     return Image.fromarray(simulated)

#     @staticmethod
#     def rgb_to_cmyk(r, g, b):
#         """Converts direct channel parameters to high-precision percentages."""
#         if (r, g, b) == (0, 0, 0):
#             return 0, 0, 0, 100
            
#         # Scaled values
#         rf, gf, bf = r / 255, g / 255, b / 255
#         k = 1 - max(rf, gf, bf)
        
#         c = (1 - rf - k) / (1 - k) if (1 - k) != 0 else 0
#         m = (1 - gf - k) / (1 - k) if (1 - k) != 0 else 0
#         y = (1 - bf - k) / (1 - k) if (1 - k) != 0 else 0
#         return int(c * 100), int(m * 100), int(y * 100), int(k * 100)
    
