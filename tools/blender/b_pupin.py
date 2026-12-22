"""Pupin Hall's own part, the name over the door on 120th Street:  blender -b --python tools/blender/b_pupin.py -- assets/models"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.environ["ONLY"] = "-"            # import the letter maker without making its own list
import letters
letters.make("txt_pupin", (["PUPIN PHYSICS LABORATORIES"], .27, 5.2, 1, 1.12, .012, "LIMESTONE"))
