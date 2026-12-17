# -*- coding: utf-8 -*-
"""给渲染好的 PDF 叠加不可见文字层（render_mode=3）：SHEET 块内文字 + A3 布局图签文字"""
import os, fitz

K=72.0/25.4
H=297.0

def _put(page, px, py, txt, h):
    try:
        page.insert_text((px*K,(H-py)*K), txt, fontsize=max(h*K,0.8),
                         fontname="china-s", render_mode=3, color=(0,0,0))
        return 1
    except Exception:
        return 0

def add_text_layer(pdf_path, doc, layout):
    ins=None
    for e in layout:
        if e.dxftype()=="INSERT" and e.dxf.name=="SHEET":
            ins=e; break
    doc2=fitz.open(pdf_path); page=doc2[0]
    n=0
    if ins is not None:
        bx=float(ins.dxf.insert.x); by=float(ins.dxf.insert.y)
        sx=float(ins.dxf.xscale or 1.0)
        blk=doc.blocks.get("SHEET")
        if blk is not None:
            for t in blk:
                if t.dxftype()!="TEXT": continue
                txt=t.dxf.text
                if not txt.strip(): continue
                try:
                    p = t.dxf.align_point if (t.dxf.halign or t.dxf.valign) else t.dxf.insert
                    if p is None: p=t.dxf.insert
                except Exception:
                    p=t.dxf.insert
                n += _put(page, bx+float(p.x)*sx, by+float(p.y)*sx, txt, float(t.dxf.height)*sx)
    # 布局（图签）自身的文字：直接是纸面 mm
    for t in layout:
        if t.dxftype()!="TEXT": continue
        txt=t.dxf.text
        if not txt.strip(): continue
        try:
            p = t.dxf.align_point if (t.dxf.halign or t.dxf.valign) else t.dxf.insert
            if p is None: p=t.dxf.insert
        except Exception:
            p=t.dxf.insert
        n += _put(page, float(p.x), float(p.y), txt, float(t.dxf.height))
    tmp=pdf_path+".tmp.pdf"
    doc2.save(tmp); doc2.close()
    os.replace(tmp, pdf_path)
    return n