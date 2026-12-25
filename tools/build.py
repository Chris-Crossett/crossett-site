#!/usr/bin/env python3
"""Copy the shared head, header and footer into every page.

Each page marks the shared regions with comment pairs:
    <!-- @head -->...<!-- /@head -->
    <!-- @header -->...<!-- /@header -->
    <!-- @footer -->...<!-- /@footer -->
Edit tools/partials/*.html, then run:  python3 tools/build.py
--check exits 1 (and writes nothing) if any page is out of date.
"""
import pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PARTS = {n: (ROOT / 'tools' / 'partials' / f'{n}.html').read_text(encoding='utf-8').rstrip('\n') for n in ('head', 'header', 'footer')}

def sync(text, name):
    pat = re.compile(r'(<!-- @%s -->)(.*?)(<!-- /@%s -->)' % (name, name), re.S)
    found = len(pat.findall(text))
    if found != 1:
        raise SystemExit(f'expected exactly one @{name} region, found {found}')
    return pat.sub(lambda m: m.group(1) + '\n' + PARTS[name] + '\n' + m.group(3), text)

def main():
    check = '--check' in sys.argv
    stale = []
    pages = sorted(p for p in ROOT.glob('*.html') if p.name != '404.html' and not p.name.startswith('google'))  # google*.html: Search Console proof, served as is
    for page in pages:
        old = page.read_text(encoding='utf-8')
        if 'http-equiv="refresh"' in old:  # redirect stub for a retired page
            continue
        try:
            new = old
            for n in PARTS:
                new = sync(new, n)
        except SystemExit as e:
            raise SystemExit(f'{page.name}: {e}')
        if new != old:
            stale.append(page.name)
            if not check:
                page.write_text(new, encoding='utf-8')
    print(f'{len(pages)} pages, {len(stale)} {"out of date" if check else "updated"}: {", ".join(stale) or "-"}')
    if check and stale:
        sys.exit(1)

if __name__ == '__main__':
    main()
