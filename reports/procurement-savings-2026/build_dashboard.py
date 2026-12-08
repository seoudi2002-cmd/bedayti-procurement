"""Build the interactive savings dashboard (single self-contained HTML) from pack.json."""
import json, base64, pathlib
H = pathlib.Path(__file__).parent
b64 = lambda f: base64.b64encode((H / 'src' / f).read_bytes()).decode()
P = json.loads((H / 'pack.json').read_text())
s = (H / 'dash_template.html').read_text()
for k, f in {'__GE300__': 'ge-300.woff2', '__GE500__': 'ge-500.woff2', '__GE700__': 'ge-700.woff2',
             '__CG400__': 'cg-400.woff2', '__CG700__': 'cg-700.woff2', '__EMB__': 'emblem-white.png',
             '__LOGO__': 'logo-ar-vertical-white.svg'}.items():
    s = s.replace(k, b64(f))
s = s.replace('__DATA__', json.dumps(P, ensure_ascii=False).replace('</', '<\\/'))
(H / 'out' / 'لوحة وفر المشتريات 2026.html').write_text(s)
(H / 'dashboard.html').write_text(s)
print(len(s) // 1024, 'KB')
