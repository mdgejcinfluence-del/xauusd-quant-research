"""Generateur PDF minimal (texte, sans dependance): suffisant pour les catalogues versionnes.
Pour une mise en page riche, brancher reportlab plus tard; le contenu reste genere par ce module."""
def _esc(s): return str(s).replace("\\","/").replace("(","[").replace(")","]")
def make_pdf(lines, path, title="META ALPHA"):
    pages=[]; chunk=48
    for i in range(0,max(1,len(lines)),chunk): pages.append(lines[i:i+chunk])
    objs=[]; content_ids=[]
    for p in pages:
        txt="BT /F1 13 Tf 56 800 Td (%s) Tj ET\n"%_esc(title)
        y=770
        for ln in p:
            txt+="BT /F1 9 Tf 56 %d Td (%s) Tj ET\n"%(y,_esc(ln)[:110]); y-=15
        content_ids.append(len(objs)+1); objs.append(f"<< /Length {len(txt)} >>\nstream\n{txt}endstream")
    font_id=len(objs)+1; objs.append("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")
    page_ids=[]
    for cid in content_ids:
        page_ids.append(len(objs)+1); objs.append(f"<< /Type /Page /Parent {font_id+1} 0 R /MediaBox [0 0 595 842] /Contents {cid} 0 R /Resources << /Font << /F1 {font_id} 0 R >> >> >>")
    pages_id=len(objs)+1; kids=" ".join(f"{i} 0 R" for i in page_ids); objs.append(f"<< /Type /Pages /Kids [{kids}] /Count {len(page_ids)} >>")
    # corrige le Parent des pages
    objs=[o.replace(f"/Parent {font_id+1} 0 R",f"/Parent {pages_id} 0 R") for o in objs]
    catalog_id=len(objs)+1; objs.append(f"<< /Type /Catalog /Pages {pages_id} 0 R >>")
    out=["%PDF-1.4"]; offsets=[]
    for i,o in enumerate(objs,1):
        offsets.append(sum(len(x)+1 for x in out)); out.append(f"{i} 0 obj\n{o}\nendobj")
    xref=sum(len(x)+1 for x in out); out.append(f"xref\n0 {len(objs)+1}\n0000000000 65535 f \n"+"".join(f"{o:010d} 00000 n \n" for o in offsets))
    out.append(f"trailer\n<< /Size {len(objs)+1} /Root {catalog_id} 0 R >>\nstartxref\n{xref}\n%%EOF")
    pathlib.Path(path).write_bytes(("\n".join(out)).encode("latin-1","replace"))
import pathlib
