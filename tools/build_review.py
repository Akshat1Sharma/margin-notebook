"""Build the optional self-contained desktop review/export template from the PWA sources."""
from pathlib import Path
import re
root=Path(__file__).resolve().parents[1]
html=(root/'index.html').read_text()
html=html.replace('<link rel="stylesheet" href="assets/styles.css">','<style>'+(root/'assets/styles.css').read_text()+'</style>')
html=re.sub(r'<link rel="(?:manifest|apple-touch-icon)"[^>]+>','',html)
js=[]
for f in ['developer.js','store.js','symbols.js','ink.js','drive.js','app.js']:
    s=(root/'src'/f).read_text();s=re.sub(r'^import .*?;\n','',s,flags=re.M);s=re.sub(r'\bexport (?=(const|function|class)\b)','',s);js.append(s)
source='\n'.join(js)
assert '</script' not in source.lower(), 'Escape literal script terminator before bundling'
cat=(root/'data/catalog.json').read_text().replace('<','\\u003c')
html=html.replace('<script type="module" src="src/app.js"></script>', '<script id="catalog-embedded" type="application/json">'+cat+'</script><script id="backup-embedded" type="application/json">null</script><script type="module">'+source+'</script>')
(root/'review.html').write_text(html)
print('Built review.html')
