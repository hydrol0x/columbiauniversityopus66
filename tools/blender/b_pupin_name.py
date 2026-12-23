"""The name over the plaza door of Pupin Hall, bronze capitals along the front of the canopy:  blender -b --python tools/blender/b_pupin_name.py -- assets/models"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.environ["ONLY"] = "-"            # import the letter maker without making its own list
import letters
letters.make("txt_pupinlab", (["Pupin Physics Laboratories"], .20, 3.72, 1, 1.12, .010, "BRONZE"))
