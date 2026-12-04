import re, os
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, 'Reduction.dc.html'), encoding='utf8').read()
js = re.search(r'data-dc-script[^>]*>([\s\S]*?)</script>', src).group(1)
xdc = re.search(r'<x-dc>([\s\S]*?)</x-dc>', src).group(1)
m = re.search(r'<helmet>([\s\S]*?)</helmet>', xdc); helm = m.group(1) if m else ''
body = re.sub(r'<helmet>[\s\S]*?</helmet>', '', xdc)
body = body.replace('<sc-for ', '<template data-k="for" ').replace('</sc-for>', '</template>').replace('<sc-if ', '<template data-k="if" ').replace('</sc-if>', '</template>')
assert '</script' not in js.lower().replace('</script>', '') 
runtime = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'runtime.js'), encoding='utf8').read()
html = f'''<!doctype html>
<html lang="th">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>CarbonCal · การลดการปล่อย (ต้นแบบ)</title>
<meta name="robots" content="noindex, nofollow">
<meta name="description" content="ต้นแบบหน้าจอเมนูการลดการปล่อยของ CarbonCal · ข้อมูลตัวอย่าง ไม่เชื่อมระบบจริง">
{helm}
</head>
<body>
<template id="dc-template">{body}</template>
<div id="app"></div>
<noscript>ต้องเปิด JavaScript เพื่อดูต้นแบบนี้</noscript>
<script>
{runtime}
</script>
<script>
{js}
</script>
<script>DCBoot(Component);</script>
</body>
</html>
'''
out = os.path.join(HERE, '..', 'index.html')
open(out, 'w', encoding='utf8').write(html)
print('ok', len(html))
