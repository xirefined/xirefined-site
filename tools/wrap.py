"""Writes site/_w.html: the page in the skeleton the Artifact tool wraps it in (doctype, charset, viewport), for local tests."""
import os
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); S = os.path.join(H, 'site')
src = open(os.path.join(S, 'index.html'), encoding='utf-8').read()
open(os.path.join(S, '_w.html'), 'w', encoding='utf-8', newline='\n').write(
  '<!doctype html><html lang="en"><head><meta charset=utf8><meta name=viewport content="width=device-width,initial-scale=1,viewport-fit=cover"></head><body>' + src + '</body></html>')
print('ok')
