"""Put transparent renders on a white background, so a black board still shows on dark web pages.  KiCad's --background opaque has no effect on PNGs."""
import sys, numpy as np, wx
app = wx.App(False); wx.Log.SetLogLevel(0)
for path in sys.argv[1:]:
    im = wx.Image(path)
    if not im.HasAlpha(): continue
    w, h = im.GetSize(); rgb = np.frombuffer(bytes(im.GetData()), np.uint8).reshape(h, w, 3); a = np.frombuffer(bytes(im.GetAlpha()), np.uint8).reshape(h, w, 1) / 255
    out = wx.Image(w, h); out.SetData((rgb*a + 255*(1 - a)).round().astype(np.uint8).tobytes()); assert out.SaveFile(path, wx.BITMAP_TYPE_PNG)
