"""Check the notebook, the Dart decoder and the TS decoder agree on field names.

Reads the contract from the notebook's SOURCE rather than from one run's output, so
it stays valid whether or not the last run published anything.
"""
import json, pathlib, re

R = pathlib.Path(r'D:\Flutter apps\Radar')
dart = (R / 'lib/features/market/models/egx_signals.dart').read_text(encoding='utf-8')
ts = (R / 'site/lib/egx-signals.ts').read_text(encoding='utf-8')

nb = json.loads(pathlib.Path('egx_analysis.ipynb').read_text(encoding='utf-8'))
src = next(''.join(c['source']) for c in nb['cells']
           if c['cell_type'] == 'code' and 'def signals_document' in ''.join(c['source']))

body = src[src.index('def signals_document'):]
# every 'camelCaseKey': written by the reshaper
keys = sorted({m.group(1) for m in re.finditer(r"'([a-z][a-zA-Z0-9]*)':", body)})
# drop the ones that are lookups into the generic payload, not emitted keys
lookups = {'ok', 'error', 'path', 'size', 'doc', 'counts'}
keys = [k for k in keys if k not in lookups]

print(f'مفاتيح يكتبها النوتبوك: {len(keys)}')
miss_dart = [k for k in keys if f"'{k}'" not in dart]
miss_ts = [k for k in keys if f'raw.{k}' not in ts and f'{k}:' not in ts]

print('ناقصة في Dart :', ', '.join(miss_dart) or 'لا شيء')
print('ناقصة في TS   :', ', '.join(miss_ts) or 'لا شيء')

# and the reverse: a decoder reading a key nobody writes
dart_keys = set(re.findall(r"(?:raw|map|m)\['([a-zA-Z0-9]+)'\]", dart))
ts_keys = set(re.findall(r'(?:raw|m)\.([a-zA-Z][a-zA-Z0-9]*)', ts))
ts_keys -= {'symbol', 'close', 'toDate', 'trim'}
orphan_dart = sorted(dart_keys - set(keys))
orphan_ts = sorted(ts_keys - set(keys))
print('يقرأها Dart ولا أحد يكتبها :', ', '.join(orphan_dart) or 'لا شيء')
print('يقرأها TS ولا أحد يكتبها   :', ', '.join(orphan_ts) or 'لا شيء')

clean = not (miss_dart or miss_ts or orphan_dart or orphan_ts)
print()
print('النتيجة:', 'الأطراف الثلاثة متطابقة ✓' if clean else 'فيه اختلاف — راجع فوق')
