from pathlib import Path
import re

p = Path('app/src/main/assets/index.html')
s = p.read_text(encoding='utf-8')
old = '<button type="button" class="btn light" onclick="editStudent(${JSON.stringify(st.id)})">تعديل</button><button type="button" class="btn light" onclick="archiveStudent(${JSON.stringify(st.id)})">أرشفة</button>'
new = '<button type="button" class="btn light" onclick="editStudent(${JSON.stringify(st.id)})">تعديل</button><button type="button" class="btn danger" onclick="removeStudent(${JSON.stringify(st.id)})">حذف</button><button type="button" class="btn light" onclick="archiveStudent(${JSON.stringify(st.id)})">أرشفة</button>'
if new not in s:
    if s.count(old) != 1:
        raise SystemExit(f'Expected exactly one student row action sequence, found {s.count(old)}')
    s = s.replace(old, new, 1)
    p.write_text(s, encoding='utf-8')

g = Path('app/build.gradle')
gs = g.read_text(encoding='utf-8')
gs, n1 = re.subn(r'versionCode\\s+428', 'versionCode 429', gs, count=1)
gs, n2 = re.subn(r"versionName\\s+'3\\.8\\.48'", "versionName '3.8.49'", gs, count=1)
if n1 != 1 or n2 != 1:
    raise SystemExit(f'Could not update version metadata: code={n1}, name={n2}')
g.write_text(gs, encoding='utf-8')
