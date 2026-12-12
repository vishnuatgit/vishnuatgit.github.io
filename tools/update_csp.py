# Refreshes each page's Content-Security-Policy hash after its inline theme script changes.
#
#   python tools/update_csp.py            writes the new hashes
#   python tools/update_csp.py --check    only checks them (exit code 1 if one is out of date)
import base64
import glob
import hashlib
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
check = '--check' in sys.argv
stale = 0
for path in sorted(glob.glob(os.path.join(ROOT, '*.html')) + glob.glob(os.path.join(ROOT, 'projects', '*.html'))):
    with open(path, encoding='utf-8', newline='') as f:
        page = f.read()
    script = re.search(r'<script>(.*?)</script>', page, re.S).group(1).replace('\r\n', '\n')   # browsers hash it with \n
    digest = base64.b64encode(hashlib.sha256(script.encode()).digest()).decode()
    updated = re.sub(r"'sha256-[A-Za-z0-9+/=]+'", f"'sha256-{digest}'", page)
    if updated != page:
        stale += 1
        print(('out of date: ' if check else 'updated: ') + os.path.relpath(path, ROOT))
        if not check:
            with open(path, 'w', encoding='utf-8', newline='') as f:
                f.write(updated)
print('all hashes are current' if not stale else f'{stale} page(s) changed')
sys.exit(1 if check and stale else 0)
