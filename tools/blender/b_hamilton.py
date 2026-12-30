"""Hamilton Hall's own parts:  blender -b --python tools/blender/b_hamilton.py -- assets/models
The two inscriptions; the giant columns and the carvings of the south front: b_hamilton_front.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.environ["ONLY"] = "-"            # import the letter maker without making its own list
import letters
letters.make("txt_hamilton_frieze", (["·HAMILTON·"], .40, 5.0, 1, 1.42, .02, "LIMESTONE"))
letters.make("txt_hamilton_small", (["HAMILTON"], .11, .95, 1, 1.15, .006, "LIMESTONE"))
