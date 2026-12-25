"""Hamilton Hall's own parts:  blender -b --python tools/blender/b_hamilton.py -- assets/models
The giant Ionic columns (measured 1.0 m across at the foot, 10.26 m tall above the plinth block) and the two inscriptions."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.environ["ONLY"] = "-"            # import the letter maker without making its own list
import letters, columns
letters.make("txt_hamilton_frieze", (["·HAMILTON·"], .40, 5.0, 1, 1.42, .02, "LIMESTONE"))
letters.make("txt_hamilton_small", (["HAMILTON"], .11, .95, 1, 1.15, .006, "LIMESTONE"))
row = ("col_ionic_hamilton", "ionic", 10.26, .51, .435, True, "LIMESTONE", "LIMESTONE")
columns.reset(); columns.ship(row[0], [columns.column(*row, lod=i) for i in range(3)], dist=(33, 113, 1e9), ao=.8)
