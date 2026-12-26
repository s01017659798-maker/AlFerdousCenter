from pathlib import Path
import base64, lzma
here = Path(__file__).parent
payload = ''.join((here / f'sales-accounting-3.8.37.part{i}.b64').read_text(encoding='ascii').strip() for i in (1, 2, 3))
source = lzma.decompress(base64.b64decode(payload)).decode('utf-8')
exec(compile(source, str(here / 'sales-accounting-3.8.37-payload.py'), 'exec'), globals())
