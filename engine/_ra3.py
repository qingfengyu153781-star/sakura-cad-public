# -*- coding: utf-8 -*-
import sys, os, ezdxf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from ezdxf.addons.drawing import RenderContext, Frontend
from ezdxf.addons.drawing.matplotlib import MatplotlibBackend

src=sys.argv[1]; out=sys.argv[2]; layout=sys.argv[3] if len(sys.argv)>3 else "A3"
d=ezdxf.readfile(src)
lay=d.layouts.get(layout)
fig=plt.figure(figsize=(420/25.4, 297/25.4), dpi=140)
ax=fig.add_axes([0,0,1,1])
# ezdxf hatching jitters baseline origins to avoid coincident intersections.
import random
random.seed(145)
Frontend(RenderContext(d), MatplotlibBackend(ax)).draw_layout(lay, finalize=False)
ax.set_xlim(0,420); ax.set_ylim(0,297); ax.set_aspect("equal")
ax.set_axis_off()
fig.savefig(out, dpi=140, facecolor="white")
plt.close(fig)
extra=""
if out.lower().endswith(".pdf"):
    import _pdftext
    n=_pdftext.add_text_layer(out, d, lay)
    extra=" textlayer=%d"%n
print("wrote", out, os.path.getsize(out)+len(extra)*0, extra)