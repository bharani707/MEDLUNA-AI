from io import BytesIO
from PIL import Image
from medluna.document_parser import extract_document_text,_ocr
import medluna.document_parser as parser

def test_large_image(monkeypatch):
    image=Image.new("RGB",(2,2))
    buf=BytesIO()
    image.save(buf,format="PNG")
    class Large:
        width=5000
        height=5000
        size=(5000,5000)
        def __enter__(self): return self
        def __exit__(self,*args): pass
        def convert(self,*args): raise AssertionError("must reject before conversion")
    monkeypatch.setattr(parser.Image,"open",lambda *a,**k:Large())
    result=extract_document_text(buf.getvalue(),"x.png")
    assert not result.text and "pixel limit" in result.warnings[0]

def test_ocr_timeout(monkeypatch):
    def fake(*args,**kwargs):
        assert kwargs["timeout"]==15
        return "synthetic"
    monkeypatch.setattr(parser.pytesseract,"image_to_string",fake)
    assert _ocr(Image.new("RGB",(2,2)),"eng")=="synthetic"
