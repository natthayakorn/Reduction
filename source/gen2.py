# Interactive version of the legacy (existing CarbonCal) pages.
# Reuses the page builders in gen_legacy.py and adds: working buttons, dialogs, menus,
# sub-pages, sortable/toggleable charts, hover tooltips. Writes legacy.html and legacy_meta.json.
import json, re
src = open('gen_legacy.py').read()
exec(src[:src.index('out = [ov_total()')])

META = {'pages': [], 'mods': [], 'toasts': {}, 'sels': {}, 'flags': {}, 'eqs': []}
def REQ(n, v):
    if [n, v] not in META['eqs']: META['eqs'].append([n, v])
_page = page
def page(key, body, grey=False):
    META['pages'].append(key); return _page(key, body, grey)

def OPEN(key):
    if key not in META['mods']: META['mods'].append(key)
    return '{{ lgOpen.' + key + ' }}'
def TOAST(tid, msg):
    tid = re.sub(r'[^A-Za-z0-9_]', '_', tid)
    META['toasts'][tid] = msg; return '{{ lgToastFn.' + tid + ' }}'
def FLAG(name, default=True):
    META['flags'][name] = default; return name
def eqkey(name, val):
    return 'lgEq.' + name + '__' + re.sub(r'[^A-Za-z0-9]', '_', val)

def btn(label, icon=PLUS, color=NAVY, click=None):
    c = f' onClick="{click}"' if click else ''
    return f'<button class="lgbtn" style="background: {color}"{c}>{icon}{label}</button>'
def btn2(label, click=None, danger=False):
    c = f' onClick="{click}"' if click else ''
    return f'<button class="lgbtn2{" danger" if danger else ""}"{c}>{label}</button>'

def selx(name, opts, default=None, w=None):
    default = default if default is not None else opts[0][0]
    META['sels'][name] = default
    o = ''.join(f'<option value="{v}">{l}</option>' for v, l in opts)
    return f'<select class="lgsel" value="{{{{ lgVal.{name} }}}}" onChange="{{{{ lgSel.{name} }}}}">{o}</select>{CHEV.replace("margin-left: auto;", "margin-left: -26px; pointer-events: none;")}'
def selu(name, opts, default=None):
    default = default if default is not None else opts[0][0]
    META['sels'][name] = default
    o = ''.join(f'<option value="{v}">{l}</option>' for v, l in opts)
    return f'<span class="lgselu"><select value="{{{{ lgVal.{name} }}}}" onChange="{{{{ lgSel.{name} }}}}" aria-label="เรียงลำดับ">{o}</select>{CHEV.replace("margin-left: auto;", "margin-left: -22px; pointer-events: none;")}</span>'
SORT = [('desc', 'มากไปน้อย'), ('asc', 'น้อยไปมาก')]
def ifv(name, val, inner):
    REQ(name, val)
    return f'<sc-if value="{{{{ {eqkey(name, val)} }}}}" hint-placeholder-val="{{{{ false }}}}">{inner}</sc-if>'

def modal(key, title, body, width=640, foot=''):
    OPEN(key)
    f = f'<div class="lgdf">{foot}</div>' if foot else ''
    return f'''<sc-if value="{{{{ lgMod.{key} }}}}" hint-placeholder-val="{{{{ false }}}}"><div class="lgov"><div class="lgback" onClick="{{{{ lgClose }}}}"></div><div class="lgdlg" role="dialog" aria-modal="true" aria-label="{title}" style="width: min({width}px, calc(100vw - 32px))"><div class="lgdh"><strong>{title}</strong><button class="lgx" onClick="{{{{ lgClose }}}}" aria-label="ปิด">✕</button></div><div class="lgdb">{body}</div>{f}</div></div></sc-if>'''
def menu(key, items, right=True):
    OPEN(key)
    it = ''.join(f'<button class="lgmi{" danger" if d else ""}" onClick="{c}">{l}</button>' for l, c, d in items)
    return f'<sc-if value="{{{{ lgMod.{key} }}}}" hint-placeholder-val="{{{{ false }}}}"><span class="lgback clear" onClick="{{{{ lgClose }}}}"></span><span class="lgmenu" style="{"right: 0" if right else "left: 0"}">{it}</span></sc-if>'

def field(label, inner, req=False, full=False):
    star = ' <span style="color: #D9453B">*</span>' if req else ''
    return f'<label class="lgff" style="{"grid-column: 1 / -1" if full else ""}"><span>{label}{star}</span>{inner}</label>'
def inp(ph='', val='', dis=False):
    return f'<input class="lgin" placeholder="{ph}" value="{val}"{" disabled" if dis else ""}>'
def dsel(name, opts, ph=None):
    o = (f'<option value="">{ph}</option>' if ph else '') + ''.join(f'<option value="{v}">{v}</option>' for v in opts)
    META['sels'][name] = '' if ph else opts[0]
    return f'<span class="lgsw"><select class="lgin" value="{{{{ lgVal.{name} }}}}" onChange="{{{{ lgSel.{name} }}}}">{o}</select></span>'
def grid2(*fs):
    return '<div class="lgfg">' + ''.join(fs) + '</div>'

# ---------------------------------------------------------------- charts with tooltips, sort and legend toggles
def hbars(items, mx, ticks, color=PUR, unit='tCO₂e', label_w=150, h=26, total=None):
    rows = ''
    tot = total or sum(v for _, v in items) or 1
    for name, v in items:
        w = max(0.6, v / mx * 100)
        tip = f'{name}&#10;{v / tot * 100:.2f}%   {v:,.2f} {unit}'
        rows += f'<div class="lghrow" style="height: {h + 14}px"><span style="flex: 0 0 {label_w}px; font-size: 12px; text-align: right; white-space: nowrap; overflow: hidden; text-overflow: ellipsis" title="{name}">{name}</span><div style="flex: 1; position: relative; height: {h}px"><span class="lgtip" data-tip="{tip}" style="position: absolute; left: 0; top: 0; bottom: 0; width: {w:.2f}%; background: {color}; border-radius: 0 3px 3px 0"></span></div></div>'
    tk = ''.join(f'<span>{t}</span>' for t in ticks)
    return f'<div class="lghb">{rows}<div class="lgticks" style="margin-left: {label_w + 10}px">{tk}</div><div style="text-align: center; font-size: 12px; margin-left: {label_w + 10}px">{unit}</div></div>'

def sortbars(cid, items, mx, ticks, **kw):
    asc = sorted(items, key=lambda x: x[1]); desc = list(reversed(asc))
    return ifv(cid, 'desc', hbars(desc, mx, ticks, **kw)) + ifv(cid, 'asc', hbars(asc, mx, ticks, **kw))

def legend_toggles(cid, legend):
    return ''.join(f'<label class="lglg"><input type="checkbox" checked="{{{{ lgF.{FLAG(cid + "_" + str(i))} }}}}" onChange="{{{{ lgT.{cid}_{i} }}}}"><span class="cbk2"></span><span style="width: 14px; height: 14px; background: {c}"></span>{n}</label>' for i, (n, c) in enumerate(legend))

def stacked_month(data, mx, ticks, legend, h=240, cid='m'):
    idx = {n: i for i, (n, c) in enumerate(legend)}
    cols = ''
    for i, m in enumerate(MONTHS):
        segs = data.get(i, [])
        tot = sum(v for _, _, v in segs)
        tip = m + ' 2026' + ''.join(f'&#10;{n}: {v:.2f} tCO₂e' for n, c, v in segs)
        inner = ''.join(f'<span style="display: {{{{ lgDisp.{cid}_{idx.get(n, 0)} }}}}; height: {v / mx * h:.1f}px; background: {c}"></span>' for (n, c, v) in reversed(segs))
        bar = f'<div class="lgtip" data-tip="{tip}" style="width: 16px; display: flex; flex-direction: column">{inner}</div>' if segs else ''
        cols += f'<div style="flex: 1; display: flex; flex-direction: column; align-items: center; gap: 8px; border-right: 1px dashed #E6E6E6"><div style="height: {h}px; width: 100%; display: flex; flex-direction: column; justify-content: flex-end; align-items: center">{bar}</div><span style="font-size: 12px">{m}</span></div>'
    yt = ''.join(f'<span style="position: absolute; right: 0; bottom: {t / mx * h + 22:.0f}px; transform: translateY(50%); font-size: 11px">{t}</span>' for t in ticks)
    return f'''<div style="display: flex; justify-content: flex-end; flex-wrap: wrap; gap: 10px 22px">{legend_toggles(cid, legend)}</div>
<div style="display: flex; gap: 10px; align-items: stretch"><div style="position: relative; width: 44px; flex: 0 0 44px"><span style="position: absolute; top: -18px; right: 0; font-size: 12px">tCO₂e</span>{yt}</div><div style="flex: 1; display: flex; border-left: 1px solid #E6E6E6; padding-top: 6px">{cols}</div></div>'''

def month_table(data, legend):
    head = '<th>หมวด</th>' + ''.join(f'<th style="text-align: right">{m}</th>' for m in MONTHS) + '<th style="text-align: right">รวม</th>'
    rows = ''
    for n, c in legend:
        vals = [sum(v for nn, cc, v in data.get(i, []) if nn == n) for i in range(12)]
        rows += f'<tr><td style="white-space: nowrap"><span style="display: inline-block; width: 10px; height: 10px; background: {c}; margin-right: 8px"></span>{n}</td>' + ''.join(f'<td style="text-align: right">{v:.2f}</td>' if v else '<td style="text-align: right; color: #BDBDBD">0.00</td>' for v in vals) + f'<td style="text-align: right; font-weight: 600">{sum(vals):.2f}</td></tr>'
    return f'<div class="lgtw"><table class="lgtb" style="font-size: 13px"><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table></div>'

# ---------------------------------------------------------------- overview (interactive)
ORGS = ['Locarb Banking HQ', 'สาขาโล-คาร์บ', 'สาขาอุตรดิตถ์']
def ov_filters(pid='ov'):
    suborg = f'''<div class="lgf lgclick" style="flex: 1 1 460px" onClick="{OPEN('suborg_' + pid)}"><span class="lgl">องค์กรย่อย</span>{chips('Locarb Banking HQ', 'สาขาโล-คาร์บ', more='+1')}</div>'''
    pop = menu('suborg_' + pid, [], right=False).replace('<span class="lgmenu" style="left: 0"></span>', '<span class="lgmenu" style="left: 0; top: 48px; width: 420px">' + ''.join(f'<label class="lgmi" style="display: flex; gap: 10px; align-items: center"><input type="checkbox" checked="{{{{ lgF.{FLAG("org_" + str(i))} }}}}" onChange="{{{{ lgT.org_{i} }}}}" style="accent-color: {TEAL}; width: 16px; height: 16px">{o}</label>' for i, o in enumerate(ORGS)) + '</span>')
    yrs = [('2026', '2026'), ('2025', '2025'), ('2024', '2024')]
    return f'''          <div class="lgfilters">
            <span class="lgpopw" style="flex: 1 1 460px; display: flex; min-width: 0; max-width: 100%">{suborg}{pop}</span>
            {fld('ปีเริ่มต้น', CAL + selx('ov_y1', yrs), '200px')}
            <span style="font-size: 15px">ถึง</span>
            {fld('ปีสิ้นสุด', CAL + selx('ov_y2', yrs), '200px')}
            <button class="lglink" onClick="{TOAST('ov_default', 'คืนค่าตัวกรองเป็นค่าเริ่มต้นแล้ว')}">ค่าเริ่มต้น</button>
            <button class="lgexp" onClick="{TOAST('ov_export', 'กำลังส่งออกรายงานการปล่อย GHGs เป็นไฟล์ Excel')}" title="ส่งออก" aria-label="ส่งออก"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="1.6" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2"></rect><path d="M12 9v6M9 12l3 3 3-3M3 9h18"></path></svg></button>
          </div>'''

def see_more(key=None):
    c = f' onClick="{OPEN(key)}"' if key else ''
    return f'<div style="text-align: right"><button class="lglink"{c}>ดูเพิ่มเติม</button></div>'

def sortsel(cid):
    return f'<span style="display: flex; align-items: center; gap: 8px">{SORTI}{selu(cid, SORT)}</span>'

ASSETS = [('รถยนต์ กข 9886', 8.6), ('รถยนต์ กก 2221', 4.95), ('มิเตอร์ไฟฟ้า ชั้น 1', 1.25), ('กข 8888', 1.15), ('มิเตอร์น้ำ ชั้น 1', 0.7)]
SOURCES = [('Gasohol 95', 13.42), ('Gasohol E20', 1.16), ('Electricity; grid mix (MEA / PEA)', 1.11), ('Provincial Waterworks Authority (PWA)', 0.55), ('(Resell) Electricity; grid mix (MEA / PEA)', 0.08)]
MDATA = {0: [('ขอบเขตที่ 3', S3, 0.42)], 9: [('ขอบเขตที่ 1', S1, 12.15), ('ขอบเขตที่ 2', S2, 0.95), ('ขอบเขตที่ 3', S3, 2.36), ('นอกขอบเขต', OUT, 0.97)]}
MLEG = [('ขอบเขตที่ 1', S1), ('ขอบเขตที่ 2', S2), ('ขอบเขตที่ 3', S3), ('นอกขอบเขต', OUT)]

def biz_chart(cid, parts, mx, ticks):
    segs = ''.join(f'<span class="lgtip" data-tip="Locarb Banking HQ&#10;{n}: {v:.2f} tCO₂e" style="display: {{{{ lgDisp.{cid}_{i} }}}}; width: {v / mx * 100:.2f}%; background: {c}"></span>' for i, (n, c, v) in enumerate(parts))
    return f'''<div style="display: flex; justify-content: flex-end; flex-wrap: wrap; gap: 10px 22px">{legend_toggles(cid, [(n, c) for n, c, v in parts])}</div>
<div style="display: flex; align-items: center; gap: 10px"><span style="flex: 0 0 150px; font-size: 12px; text-align: right">Locarb Banking HQ</span><div style="flex: 1; display: flex; height: 64px">{segs}</div></div>
<div class="lgticks" style="margin-left: 160px">{''.join(f'<span>{t}</span>' for t in ticks)}</div><div style="text-align: center; font-size: 12px; margin-left: 160px">tCO₂e</div>'''

def ov_total():
    kp = f'''<div class="lggrid5">
  {kpi('การปล่อย GHGs', '15.88 tCO₂e', 'การปล่อย GHGs ทั้งหมด (ขอบเขต 1–3)')}
  {kpi('ขอบเขตที่ 1', '76.53 %', '12.15 tCO₂e', scope_ic(S1, IC1))}
  {kpi('ขอบเขตที่ 2', '5.98 %', '0.95 tCO₂e', scope_ic(S2, IC2))}
  {kpi('ขอบเขตที่ 3', '17.49 %', '2.78 tCO₂e', scope_ic(S3, IC3))}
  {kpi('นอกขอบเขต', '6.13 %', '0.97 tCO₂e', scope_ic('#555555', ICO))}
</div>'''
    view = f'<span style="display: flex; align-items: center; gap: 8px">{SORTI}{selu("ov0_view", [("chart", "แสดงเป็นกราฟ"), ("table", "แสดงเป็นตาราง")])}</span>'
    month = card(card_head('การปล่อย GHGs', view) + ifv('ov0_view', 'chart', stacked_month(MDATA, 20, [0, 5, 10, 15, 20], MLEG, cid='ov0m')) + ifv('ov0_view', 'table', month_table(MDATA, MLEG)), 'gap: 18px; padding: 24px')
    donuts = f'''<div class="lggrid4">
  {scope_card('ขอบเขตที่ 1', S1, IC1, '12.15', [('การเผาไหม้แบบเคลื่อนที่ (บนถนน)', S1, '100.00%')])}
  {scope_card('ขอบเขตที่ 2', S2, IC2, '0.95', [('ไฟฟ้า', S2, '100.00%')])}
  {scope_card('ขอบเขตที่ 3', S3, IC3, '2.78', [('กิจกรรมที่เกี่ยวกับเชื้อเพลิงและพลังงาน', S3, '75.81%'), ('สินค้าและบริการที่ซื้อ', '#F7D08A', '24.19%')])}
  {scope_card('นอกขอบเขต', '#555555', ICO, '0.97', [('นอกขอบเขต', OUT, '100.00%')])}
</div>'''
    assets = card(card_head('การปล่อยตามสินทรัพย์', sortsel('ov0_as')) + sortbars('ov0_as', ASSETS, 9, list(range(10)), label_w=130, h=20) + see_more('see_assets'), 'gap: 14px; padding: 22px')
    sources = card(card_head('การปล่อยตามแหล่งที่มา', sortsel('ov0_so')) + sortbars('ov0_so', SOURCES, 14, [0, 2, 4, 6, 8, 10, 12, 14], label_w=130, h=20) + see_more('see_sources'), 'gap: 14px; padding: 22px')
    parts = [('ขอบเขตที่ 1', S1, 12.15), ('ขอบเขตที่ 2', S2, 0.95), ('ขอบเขตที่ 3', S3, 2.78), ('นอกขอบเขต', OUT, 0.97)]
    biz = card(card_head('การปล่อยตามโครงสร้างธุรกิจ', f'<span style="display: flex; align-items: center; gap: 12px">{SORTI}{selu("ov0_bz", SORT)}{selu("ov0_by", [("sub", "ตามองค์กรย่อย"), ("site", "ตามไซต์")])}</span>') + biz_chart('ov0b', parts, 17, list(range(18))) + see_more('see_biz'), 'gap: 14px; padding: 22px')
    return page('ov_0', ov_filters('ov0') + '\n' + ov_tabs(0) + '\n' + body(kp, month, donuts, f'<div class="lggrid2">{assets}{sources}</div>', biz, pad='18px 40px 40px'), grey=True)

def scope_card(title, color, icd, total, items):
    sid = 'sc_' + re.sub(r'[^0-9]', '', title) if re.search(r'\d', title) else 'sc_out'
    lst = ''.join(f'<div class="lgli" style="display: flex; align-items: center; gap: 10px; font-size: 13px; padding: 4px 6px; border-radius: 4px"><span style="width: 12px; height: 12px; border-radius: 3px; background: {c}; flex: 0 0 auto"></span><span style="flex: 1">{n}</span><span>{p}</span></div>' for n, c, p in items)
    segs = [(c, float(p.rstrip('%'))) for n, c, p in items]
    tip = title + ''.join(f'&#10;{n}: {p}' for n, c, p in items)
    return card(f'''<div style="display: flex; align-items: center; gap: 8px; flex-wrap: wrap">{scope_ic(color, icd)}<span style="font-size: 14px; flex: 1 1 auto">{title}{INFO}</span><span style="display: flex; align-items: center; gap: 8px">{SORTI}{selu(sid, SORT)}</span></div>
<div class="lgtip" data-tip="{tip}" style="display: flex; justify-content: center; padding: 10px 0">{donut(segs, total, size=210)}</div>{lst}''', 'gap: 12px; padding: 18px 16px')

def ov_scope(idx, key, name, color, icd, pct, t, cats, months, assets, sources, amax, ticks):
    top = f'''<div style="display: grid; grid-template-columns: minmax(0, 300px) minmax(0, 1fr); gap: 18px">
  {kpi(name, pct + ' %', t + ' / 15.88 tCO₂e', scope_ic(color, icd))}
  {card('<div style="display: flex; flex-wrap: wrap; gap: 12px 48px">' + ''.join(f'<div style="display: flex; flex-direction: column; gap: 4px; min-width: 200px"><span style="font-size: 14px">{n}</span><strong style="font-size: 18px; font-weight: 600">{p}</strong><span style="font-size: 14px">{v}</span></div>' for n, c, p, v in cats) + '</div>', 'padding: 22px 28px')}
</div>'''
    segs = [(c, float(p.rstrip(' %'))) for n, c, p, v in cats]
    lst = ''.join(f'<div class="lgli" style="display: flex; align-items: center; gap: 10px; font-size: 13px; padding: 6px 4px; border-bottom: 2px solid {c}"><span style="width: 10px; height: 18px; border-radius: 3px; background: {c}"></span><span style="flex: 1">{n}</span><span style="width: 80px; text-align: right">{p.replace(" ", "")}</span><span style="width: 110px; text-align: right; color: #9E9E9E">{v.split(" /")[0]} tCO₂e</span></div>' for n, c, p, v in cats)
    tip = name + ''.join(f'&#10;{n}: {p.replace(" ", "")}' for n, c, p, v in cats)
    catcard = card(f'''<div style="display: flex; align-items: center; gap: 8px">{scope_ic(color, icd)}<span style="font-size: 15px; font-weight: 500">หมวดหมู่ใน{name}{INFO}</span></div>
<div style="display: flex; flex-wrap: wrap; gap: 24px 56px; align-items: center"><span class="lgtip" data-tip="{tip}">{donut(segs, t, size=230)}</span><div style="flex: 1 1 380px; display: flex; flex-direction: column; gap: 8px"><div style="text-align: right; font-weight: 600">การปล่อย GHGs ทั้งหมด</div>{lst}</div></div>''', 'gap: 16px; padding: 24px')
    leg = [(n, c) for n, c, p, v in cats]
    mon = card(card_head(f'การปล่อยใน{name}') + stacked_month(months, ticks[-1], ticks, leg, cid=key + 'm'), 'gap: 18px; padding: 24px')
    biz = card(card_head('การปล่อยตามโครงสร้างธุรกิจ', f'<span style="display: flex; align-items: center; gap: 12px">{SORTI}{selu(key + "_bz", SORT)}{selu(key + "_by", [("sub", "ตามองค์กรย่อย"), ("site", "ตามไซต์")])}</span>') + hbars([('Locarb Banking HQ', float(t))], amax[0], amax[1], color=color, label_w=150, h=64) + see_more('see_biz'), 'gap: 14px; padding: 22px')
    a = card(card_head('การปล่อยตามสินทรัพย์', sortsel(key + '_as')) + sortbars(key + '_as', assets[0], assets[1], assets[2], label_w=120, h=22) + see_more('see_assets'), 'gap: 14px; padding: 22px')
    so = card(card_head('การปล่อยตามแหล่งที่มา', sortsel(key + '_so')) + sortbars(key + '_so', sources[0], sources[1], sources[2], label_w=120, h=22) + see_more('see_sources'), 'gap: 14px; padding: 22px')
    return page(key, ov_filters(key) + '\n' + ov_tabs(idx) + '\n' + body(top, catcard, mon, biz, f'<div class="lggrid2">{a}{so}</div>', pad='18px 40px 40px'), grey=True)

# ---------------------------------------------------------------- emissions: import (row menus, expand, upload flow)
IMPORTS = [('6', 'template_39_admin_1795418366709.xlsx', 'ok', '23 พ.ย. 2026', 'System Admin', 2, 2, 0), ('5', 'template_39_natthayakorn.m_1792397209436.xlsx', 'ok', '19 ต.ค. 2026', 'Natthayakorn', 12, 12, 0), ('4', 'template_39_natthayakorn.m_1792397209436.xlsx', 'warn', '19 ต.ค. 2026', 'Natthayakorn', 12, 10, 2), ('3', 'template_39_natthayakorn.m_1792388879974.xlsx', 'ok', '19 ต.ค. 2026', 'Natthayakorn', 12, 12, 0), ('2', 'template_39_natthayakorn.m_1792397209436.xlsx', 'err', '19 ต.ค. 2026', 'Natthayakorn', 12, 0, 12), ('1', 'template_39_natthayakorn.m_1792397209436.xlsx', 'err', '19 ต.ค. 2026', 'Natthayakorn', 12, 0, 12)]
def em_import():
    trs = ''
    for i, f, st, d, by, n, okn, bad in IMPORTS:
        ic = {'ok': OK, 'warn': WARN, 'err': ERR}[st]
        stt = {'ok': 'นำเข้าสำเร็จ', 'warn': 'นำเข้าสำเร็จบางส่วน', 'err': 'นำเข้าไม่สำเร็จ'}[st]
        fl = FLAG('imp_' + i, False)
        m = menu('imp_menu_' + i, [('ดาวน์โหลด', TOAST('imp_dl_' + i, 'กำลังดาวน์โหลด ' + f), False), ('ลบ', OPEN('imp_del'), True)])
        trs += f'<tr><td style="text-align: center"><button class="lgib" onClick="{{{{ lgT.{fl} }}}}" aria-label="ดูรายละเอียด" style="transform: rotate({{{{ lgRot.{fl} }}}})">⌄</button></td><td>{i}</td><td>{f}</td><td><span class="lgtip" data-tip="{stt}">{ic}</span></td><td>{d}</td><td>{by}</td><td style="text-align: center"><span class="lgpopw"><button class="lgib" onClick="{OPEN("imp_menu_" + i)}" aria-label="ตัวเลือกเพิ่มเติม">⋯</button>{m}</span></td></tr>'
        reason = '' if not bad else f'<div style="margin-top: 8px; padding: 10px 12px; background: #FFF4F2; border-radius: 4px; color: #B3261E">แถวที่ไม่สำเร็จ: {"รูปแบบวันที่ไม่ถูกต้อง (ต้องเป็น MM/YYYY)" if st == "err" else "แถว 7, 11 ไม่ระบุหน่วย"}</div>'
        trs += f'<sc-if value="{{{{ lgF.{fl} }}}}" hint-placeholder-val="{{{{ false }}}}"><tr><td></td><td colspan="6" style="background: #FAFAFA; font-size: 13px"><div style="display: flex; gap: 36px; flex-wrap: wrap"><span>จำนวนแถวทั้งหมด <strong>{n}</strong></span><span style="color: {TEAL}">นำเข้าสำเร็จ <strong>{okn}</strong></span><span style="color: #D9453B">ไม่สำเร็จ <strong>{bad}</strong></span><span>องค์กรย่อย <strong>Locarb Banking HQ</strong></span></div>{reason}</td></tr></sc-if>'
    tbl = f'<div class="lgtw"><table class="lgtb"><thead><tr><th style="width: 60px"></th><th style="width: 60px">ID</th><th>ชื่อไฟล์</th><th style="width: 110px">สถานะ</th><th style="width: 160px">วันที่อัปโหลด</th><th style="width: 180px">อัปโหลดโดย</th><th style="width: 60px"></th></tr></thead><tbody>{trs}</tbody></table></div>'
    tools = f'<div style="display: flex; flex-wrap: wrap; gap: 12px; align-items: center">{SEARCH}<div class="lgf" style="flex: 0 0 160px; height: 38px">{selx("imp_st", [("all", "ทั้งหมด"), ("ok", "สำเร็จ"), ("warn", "สำเร็จบางส่วน"), ("err", "ไม่สำเร็จ")])}</div><span style="flex: 1"></span>{btn("ดาวน์โหลดเทมเพลต", icon=FILEI, click=TOAST("imp_tpl", "กำลังดาวน์โหลดไฟล์ template_39.xlsx"))}{btn("อัปโหลดไฟล์", icon=FILEI, click=OPEN("up_1"))}</div>'
    return page('em_1', band([('เพิ่มข้อมูล', 'em_0'), ('นำเข้าข้อมูล', None)], 1) + '\n' + body(tools, tbl, pager(10, '1–6 จาก 6')))

def stepper(steps, cur):
    out = ''
    for i, s in enumerate(steps):
        done = i < cur; on = i == cur
        col = TEAL if (done or on) else '#BDBDBD'
        out += f'<div style="flex: 1; display: flex; flex-direction: column; align-items: center; gap: 8px; position: relative"><span style="width: 22px; height: 22px; border-radius: 999px; background: {col}; color: #FFFFFF; font-size: 12px; display: flex; align-items: center; justify-content: center; z-index: 1">{"✓" if done else i + 1}</span><span style="font-size: 13px; font-weight: {600 if on else 400}">{s}</span>{"" if i == len(steps) - 1 else f"<span style=\"position: absolute; top: 11px; left: 50%; width: 100%; border-top: 1px solid {TEAL if done else '#D6D6D6'}\"></span>"}</div>'
    return f'<div style="display: flex; padding: 8px 0 18px">{out}</div>'

UPSTEPS = ['อัปโหลดไฟล์', 'ตรวจสอบไฟล์', 'อัปโหลดหลักฐาน', 'ตรวจสอบหลักฐาน']
def upload_modals():
    org = f'<div style="display: flex; align-items: center; gap: 8px; color: #5B5B5B; font-size: 14px; margin: -6px 0 6px">🏢 Locarb Banking</div>'
    drop = lambda t, nxt: f'<button class="lgdrop" onClick="{OPEN(nxt)}"><span>ลากไฟล์มาวาง หรือ <span style="color: {TEAL}; font-weight: 600">เลือกไฟล์</span></span><span style="font-size: 12px; color: #818181">{t}</span></button>'
    review = table(['แถว', 'เดือน', 'องค์กรย่อย', 'สินทรัพย์', 'แหล่งที่มา', 'ปริมาณ', 'หน่วย', 'ผลตรวจ'], [(str(r), m, 'Locarb Banking HQ', a, s, q, u, '<span style="color: #0B7A6D">ถูกต้อง</span>') for r, m, a, s, q, u in [(1, '11/2026', 'มิเตอร์ไฟฟ้า ชั้น 1', '(Resell) Electricity', '1,240', 'kWh'), (2, '11/2026', 'มิเตอร์น้ำ ชั้น 1', 'PWA', '38', 'm³'), (3, '11/2026', 'รถยนต์ กข 9886', 'Gasohol 95', '210', 'ลิตร')]], ['left'] * 5 + ['right', 'left', 'left'])
    ev = [('ใบแจ้งค่าไฟฟ้า_พ.ย.2026.pdf', '184 KB'), ('ใบเสร็จน้ำมัน_กข9886.png', '9.7 KB')]
    evl = ''.join(f'<div style="display: flex; align-items: center; gap: 10px; padding: 10px 12px; border: 1px solid #E0E0E0; border-radius: 6px; font-size: 13px"><span>📄</span><span style="flex: 1">{n}</span><span style="color: #818181">{s}</span><span style="color: {TEAL}">✓</span></div>' for n, s in ev)
    return ''.join([
        modal('up_1', 'อัปโหลดไฟล์', org + stepper(UPSTEPS, 0) + drop('อัปโหลดไฟล์ขนาดไม่เกิน 5 MB (.xlsx)', 'up_2'), 860),
        modal('up_2', 'อัปโหลดไฟล์', org + stepper(UPSTEPS, 1) + '<div style="font-size: 13px; margin-bottom: 10px">template_39_admin.xlsx · 3 แถว · <span style="color: #0B7A6D">ถูกต้องทั้งหมด</span></div>' + review, 860, btn2('ย้อนกลับ', OPEN('up_1')) + btn('ถัดไป', icon='', click=OPEN('up_3'))),
        modal('up_3', 'อัปโหลดไฟล์', org + stepper(UPSTEPS, 2) + drop('อัปโหลดหลักฐาน (PDF, JPG, PNG) ขนาดไม่เกิน 5 MB ต่อไฟล์', 'up_4'), 860, btn2('ย้อนกลับ', OPEN('up_2')) + btn('ข้าม', icon='', click=OPEN('up_4'))),
        modal('up_4', 'อัปโหลดไฟล์', org + stepper(UPSTEPS, 3) + f'<div style="display: flex; flex-direction: column; gap: 8px">{evl}</div>', 860, btn2('ย้อนกลับ', OPEN('up_3')) + btn('ยืนยันการนำเข้า', icon='', click=TOAST('up_done', 'ส่งไฟล์เข้าคิวนำเข้าแล้ว ระบบจะแจ้งเมื่อประมวลผลเสร็จ (ต้นแบบ: ไม่ได้บันทึกจริง)'))),
        modal('imp_del', 'ลบไฟล์นำเข้า', '<p style="margin: 0; line-height: 1.7">ต้องการลบไฟล์นี้ใช่หรือไม่? ข้อมูลกิจกรรมที่นำเข้าจากไฟล์นี้จะไม่ถูกลบ</p>', 460, btn2('ยกเลิก', '{{ lgClose }}') + btn('ลบ', icon='', color='#D9453B', click=TOAST('imp_deleted', 'ลบไฟล์แล้ว (ต้นแบบ: ไม่ได้ลบจริง)'))),
    ])

# ---------------------------------------------------------------- add emission (2 steps)
SUBS = ['Locarb Banking HQ', 'สาขาโล-คาร์บ', 'สาขาอุตรดิตถ์']
def em_add_modals(prefix='em', title='เพิ่มข้อมูลการปล่อย GHGs'):
    s1 = grid2(field('องค์กร', inp(val='Locarb Banking', dis=True), True, True), field('องค์กรย่อย', dsel(prefix + '_sub', SUBS, 'เลือกองค์กรย่อย'), True, True), field('ไซต์', dsel(prefix + '_site', ['Locarb Banking Site', 'อาคาร 1', 'อาคารหลัก'], 'เลือกไซต์'), True, True), field('ตำแหน่งที่ตั้ง', inp('ตำแหน่งที่ตั้ง', 'กรุงเทพมหานคร'), True, True), field('กลุ่มการปล่อย GHGs', dsel(prefix + '_grp', ['พลังงาน', 'เชื้อเพลิง', 'น้ำ', 'ของเสีย'], 'เลือกกลุ่มการปล่อย GHGs'), True, True), field('ประเภทสินทรัพย์', dsel(prefix + '_atype', ['เครื่องจักร/อุปกรณ์', 'ยานพาหนะ', 'อาคาร'], 'เลือกประเภทสินทรัพย์'), True, True), field('ชื่อสินทรัพย์', dsel(prefix + '_aname', ['มิเตอร์ไฟฟ้า ชั้น 1', 'มิเตอร์น้ำ ชั้น 1', 'รถยนต์ กข 9886', 'รถยนต์ กก 2221', 'กข 8888'], 'เลือกสินทรัพย์'), True, True))
    s2 = grid2(field('แหล่งที่มา', dsel(prefix + '_src', ['(Resell) Electricity; grid mix (MEA / PEA)', 'Electricity; grid mix (MEA / PEA)', 'Gasohol 95', 'Gasohol E20', 'Provincial Waterworks Authority (PWA)'], 'เลือกแหล่งที่มา'), True, True), field('ประเภทวันที่', dsel(prefix + '_dt', ['รายเดือน', 'ช่วงวันที่'], None), True), field('เดือน / ปี', inp('MM/YYYY', '12/2026'), True), field('ปริมาณ', inp('0', '1,240'), True), field('หน่วย', inp(val='kWh', dis=True), True), field('ไฟล์หลักฐาน (ไม่บังคับ)', f'<button class="lgdrop" style="padding: 18px" onClick="{TOAST(prefix + "_ev", "แนบไฟล์หลักฐานแล้ว 1 ไฟล์")}"><span>ลากไฟล์มาวาง หรือ <span style="color: {TEAL}; font-weight: 600">เลือกไฟล์</span></span></button>', False, True), field('หมายเหตุ (ไม่บังคับ)', inp('หมายเหตุ'), False, True))
    return modal(prefix + '_add1', title + ' (1/2)', s1, 720, btn('ถัดไป', icon='', click=OPEN(prefix + '_add2'))) + modal(prefix + '_add2', title + ' (2/2)', s2, 720, btn2('ย้อนกลับ', OPEN(prefix + '_add1')) + btn('บันทึก', icon='', click=TOAST(prefix + '_saved', 'บันทึกข้อมูลแล้ว (ต้นแบบ: ไม่ได้บันทึกจริง)')))

# ---------------------------------------------------------------- eco-efficiency
def eco_dash():
    f = f'''<div style="display: flex; flex-wrap: wrap; gap: 14px; align-items: center">
  {fld('ประเภทองค์กร', selx('eco_ot', [('sub', 'องค์กรย่อย'), ('org', 'องค์กร')]), '220px')}
  {fld('องค์กรย่อย', selx('eco_sub', [(o, o) for o in SUBS]), '220px')}
  {fld('ตัวชี้วัด', selx('eco_ind', [('EI-1', 'ประสิทธิภาพเชิงนิเวศเศรษฐกิจ 2026')]), '260px')}
  {fld('ช่วงเวลา', selx('eco_per', [('y', 'ม.ค. – ธ.ค. 2026'), ('h1', 'ม.ค. – มิ.ย. 2026'), ('h2', 'ก.ค. – ธ.ค. 2026')]), '200px')}
  <button class="lgexp" onClick="{TOAST('eco_export', 'กำลังส่งออกรายงานประสิทธิภาพเชิงนิเวศเศรษฐกิจ')}" aria-label="ส่งออก"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="1.6" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2"></rect><path d="M12 9v6M9 12l3 3 3-3M3 9h18"></path></svg></button>
</div>'''
    kp = f'''<div class="lggrid3">
  {kpi('มูลค่าทางเศรษฐกิจ', '1,240.00', 'ล้านบาท · ม.ค. – ธ.ค. 2026')}
  {kpi('ผลกระทบสิ่งแวดล้อม', '15.88', 'tCO₂e · ขอบเขต 1–3')}
  {kpi('ประสิทธิภาพเชิงนิเวศเศรษฐกิจ', '78.09', 'ล้านบาท / tCO₂e · สูงขึ้น 12.4% จากปีฐาน')}
</div>'''
    vals = [(2024, 61.2, 1105.3, 18.06), (2025, 69.5, 1182.5, 17.02), (2026, 78.09, 1240.0, 15.88)]
    bars = ''.join(f'<div style="flex: 1; display: flex; flex-direction: column; align-items: center; justify-content: flex-end; gap: 8px"><span style="font-size: 13px; font-weight: 600">{v}</span><span class="lgtip" data-tip="ปี {y}&#10;มูลค่าทางเศรษฐกิจ: {e:,.2f} ล้านบาท&#10;ผลกระทบสิ่งแวดล้อม: {t} tCO₂e&#10;ประสิทธิภาพเชิงนิเวศ: {v}" style="width: 56px; height: {v / 90 * 220:.0f}px; background: {TEAL if y == 2026 else "#9FD5CC"}; border-radius: 4px 4px 0 0"></span><span style="font-size: 13px">{y}{" (ปีฐาน)" if y == 2025 else ""}</span></div>' for y, v, e, t in vals)
    chart = card(card_head('แนวโน้มประสิทธิภาพเชิงนิเวศเศรษฐกิจ (ล้านบาท / tCO₂e)') + f'<div style="display: flex; gap: 24px; height: 280px; align-items: flex-end; padding: 0 40px; border-bottom: 1px solid #E0E0E0">{bars}</div><p style="margin: 0; font-size: 13px; color: #5B5B5B">ค่ายิ่งสูง หมายถึงสร้างมูลค่าทางเศรษฐกิจได้มากขึ้นต่อการปล่อย GHGs 1 ตัน</p>', 'gap: 16px; padding: 24px')
    return page('eco_0', band([('แดชบอร์ด', None), ('เพิ่มข้อมูล', 'eco_1')], 0) + '\n' + body(f, kp, chart))

def eco_add():
    tools = f'<div style="display: flex; flex-wrap: wrap; gap: 12px; align-items: center">{SEARCH}{fld("องค์กร / องค์กรย่อย", chips("Locarb Banking (บริษัทหลัก)", "Locarb Banking HQ", more="+2"), "420px")}<span style="flex: 1"></span>{btn("เพิ่มประสิทธิภาพเชิงนิเวศเศรษฐกิจ", click="{{ lgNav.eco_new }}")}</div>'
    head = '<thead><tr><th colspan="4" style="border-right: 1px solid #2A4565"></th><th colspan="3" style="text-align: center; border-right: 1px solid #2A4565">การปรับให้เป็นมาตรฐาน (Normalization)</th><th colspan="2"></th></tr></thead>'
    rows = [('EE-3', 'ม.ค. 2026 – ธ.ค. 2026', 'Locarb Banking HQ', 'ประสิทธิภาพเชิงนิเวศเศรษฐกิจ 2026', '1,240.00', '15.88', '78.09', '2025'), ('EE-2', 'ม.ค. 2025 – ธ.ค. 2025', 'Locarb Banking HQ', 'ประสิทธิภาพเชิงนิเวศเศรษฐกิจ 2026', '1,182.50', '17.02', '69.48', '2025'), ('EE-1', 'ม.ค. 2024 – ธ.ค. 2024', 'Locarb Banking HQ', 'ประสิทธิภาพเชิงนิเวศเศรษฐกิจ 2026', '1,105.30', '18.06', '61.20', '2025')]
    rows = [r + (f'<button class="lgib" onClick="{OPEN("eco_del")}" aria-label="ลบ">🗑</button>',) for r in rows]
    return page('eco_1', band([('แดชบอร์ด', 'eco_0'), ('เพิ่มข้อมูล', None)], 1) + '\n' + body(tools, table(['ID', 'ช่วงเวลา', 'องค์กร', 'ชื่อตัวชี้วัด', 'มูลค่าทางเศรษฐกิจ', 'ผลกระทบสิ่งแวดล้อม', 'ประสิทธิภาพเชิงนิเวศ', 'ปีฐาน', ''], rows, ['left', 'left', 'left', 'left', 'right', 'right', 'right', 'left', 'center'], head_extra=head), pager(50, '1–3 จาก 3')))

def backlink(label, key):
    return f'<button class="lglink" onClick="{{{{ lgNav.{key} }}}}" style="align-self: flex-start; display: inline-flex; align-items: center; gap: 10px; font-size: 18px; font-weight: 600; color: {NAVY}; padding: 0"><span style="width: 22px; height: 22px; border: 1.5px solid {NAVY}; border-radius: 999px; display: inline-flex; align-items: center; justify-content: center; font-size: 13px">←</span>{label}</button>'

def eco_new():
    subt = f'<div style="display: flex; gap: 8px"><span style="padding: 6px 14px; border-radius: 999px; background: #D9F0EA; color: #0B7A6D; font-size: 13px; font-weight: 500">รายละเอียด</span><span style="padding: 6px 14px; font-size: 13px; color: #9E9E9E">เพิ่มข้อมูลจริง</span></div>'
    form = grid2(field('ประเภท', dsel('econ_type', ['องค์กร', 'องค์กรย่อย']), True), field('องค์กร', dsel('econ_org', ['Locarb Banking HQ', 'สาขาโล-คาร์บ'], 'เลือกองค์กร'), True), field('วันที่เริ่มต้น', inp('MM/YYYY', '01/2026'), True), field('วันที่สิ้นสุด', inp('MM/YYYY', '12/2026'), True), field('ตัวชี้วัด', dsel('econ_ind', ['ประสิทธิภาพเชิงนิเวศเศรษฐกิจ 2026 (ล้านบาท)']), True), field('ปีฐาน', dsel('econ_base', ['2026', '2025', '2024']), True), field('ประเภทผลกระทบสิ่งแวดล้อม', dsel('econ_env', ['การปล่อยขอบเขต 1–3', 'การปล่อยขอบเขต 1–2']), True), field('หมายเหตุ (ไม่บังคับ)', inp('หมายเหตุ'), False, True))
    return page('eco_new', band([('แดชบอร์ด', 'eco_0'), ('เพิ่มข้อมูล', 'eco_1')], 1) + '\n' + body(backlink('เพิ่มประสิทธิภาพเชิงนิเวศเศรษฐกิจ', 'eco_1'), '<div style="color: #5B5B5B; font-size: 14px">🏢 Locarb Banking</div>', subt, card('<strong style="font-weight: 600">ประสิทธิภาพเชิงนิเวศเศรษฐกิจ</strong>' + form + f'<div style="display: flex; justify-content: flex-end">{btn("เพิ่ม", icon="", click=TOAST("econ_add", "เพิ่มข้อมูลประสิทธิภาพเชิงนิเวศแล้ว (ต้นแบบ: ไม่ได้บันทึกจริง)"))}</div>', 'gap: 18px; padding: 24px')))

# ---------------------------------------------------------------- goal setting
def goal_dash():
    gsel = selx('gs_sel', [(g[0], g[0] + ' · ' + g[2]) for g in reversed(GOALS)], 'GS-001')
    tools = f'<div style="display: flex; flex-wrap: wrap; gap: 12px; align-items: center"><div class="lgf" style="flex: 0 1 560px"><span class="lgl">เป้าหมาย</span>{gsel}</div><span style="flex: 1"></span>{btn("เพิ่มเป้าหมาย", click="{{ lgNav.gs_new }}")}</div>'
    note = f'<div style="display: flex; align-items: center; gap: 10px; padding: 14px 18px; background: #F7F7F7; border-radius: 4px; font-size: 13px; color: {TEAL}"><span style="width: 18px; height: 18px; border-radius: 999px; border: 1.5px solid {TEAL}; display: inline-flex; align-items: center; justify-content: center; font-size: 11px">i</span><strong>หมายเหตุ:</strong> ระบบสามารถแสดงเป้าหมายได้สูงสุด 5 เป้าหมาย</div>'
    specs = {'GS-001': ('ปีฐาน 2025', '18.40', 'tCO₂e · ขอบเขต 1–2', 'เป้าหมายปี 2030', '10.67', 'tCO₂e · ลดลง 42%', '15.95', 'ลดแล้ว 13.32%', '5.28', 'tCO₂e', [2025, 2030], 18.4, 10.67, 15.95, 20, 8),
             'GS-002': ('ปีฐาน 2025', '0%', 'ไฟฟ้าหมุนเวียน', 'เป้าหมายปี 2040', '100%', 'RE100', '7%', 'ใช้แล้ว 7%', '93', '% ที่ต้องเพิ่ม', [2025, 2040], 0, 100, 7, 100, 0),
             'GS-003': ('ปีฐาน 2025', '0.1150', 'tCO₂e/คน', 'เป้าหมายปี 2028', '0.0805', 'tCO₂e/คน · ลดลง 30%', '0.0968', 'ลดแล้ว 15.83%', '0.0163', 'tCO₂e/คน', [2025, 2028], 0.115, 0.0805, 0.0968, 0.12, 0.07),
             'GS-004': ('ปีฐาน 2025', '18.40', 'tCO₂e · ขอบเขต 1–3', 'เป้าหมายปี 2050', '1.84', 'tCO₂e · ลดลง 90%', '15.95', 'ลดแล้ว 13.32%', '14.11', 'tCO₂e', [2025, 2050], 18.4, 1.84, 15.95, 20, 0)}
    blocks = ''
    for code, sp in specs.items():
        b1, v1, u1, b2, v2, u2, av, au, gv, gu, (y0, y1), base, tgt, act, top, bot = sp
        kp = f'<div class="lggrid4">{kpi(b1, v1, u1)}{kpi(b2, v2, u2)}{kpi("ค่าจริงปี 2026", av, au)}{kpi("ต้องลดเพิ่ม" if code != "GS-002" else "ยังขาด", gv, gu)}</div>'
        W, H, x0, y0p = 900, 260, 60, 20
        n = 6; yrs = [round(y0 + (y1 - y0) * i / (n - 1)) for i in range(n)]
        sx = lambda i: x0 + i * (W - x0 - 20) / (n - 1)
        sy = lambda v: y0p + (top - v) / (top - bot) * (H - y0p - 30)
        tvals = [base + (tgt - base) * i / (n - 1) for i in range(n)]
        tp = ' '.join(f'{"M" if i == 0 else "L"}{sx(i):.1f} {sy(v):.1f}' for i, v in enumerate(tvals))
        ax = sx(0) + (sx(1) - sx(0)) * (2026 - y0) / max(1, (yrs[1] - yrs[0]))
        ap = f'M{sx(0):.1f} {sy(base):.1f} L{ax:.1f} {sy(act):.1f}'
        gl = [bot + (top - bot) * k / 4 for k in range(5)]
        grid = ''.join(f'<line x1="{x0}" x2="{W - 20}" y1="{sy(v):.1f}" y2="{sy(v):.1f}" stroke="#EEEEEE"></line><text x="{x0 - 8}" y="{sy(v) + 4:.1f}" text-anchor="end" font-size="11" fill="#5B5B5B">{v:g}</text>' for v in gl)
        xl = ''.join(f'<text x="{sx(i):.1f}" y="{H - 6}" text-anchor="middle" font-size="12" fill="#041F3F">{y}</text>' for i, y in enumerate(yrs))
        svg = f'<svg viewBox="0 0 {W} {H}" width="100%" height="{H}" role="img" aria-label="เส้นทางเป้าหมายเทียบค่าจริง" style="display: block">{grid}{xl}<path d="{tp}" fill="none" stroke="{NAVY}" stroke-width="2" stroke-dasharray="6 5"></path><path d="{ap}" fill="none" stroke="{TEAL}" stroke-width="3"></path><circle cx="{sx(0):.1f}" cy="{sy(base):.1f}" r="5" fill="{TEAL}"></circle><circle cx="{ax:.1f}" cy="{sy(act):.1f}" r="5" fill="{TEAL}"></circle></svg>'
        tips = f'<div style="display: flex; gap: 22px; justify-content: flex-end; font-size: 13px"><span style="display: flex; align-items: center; gap: 8px"><span style="width: 22px; border-top: 2px dashed {NAVY}"></span>เป้าหมาย</span><span style="display: flex; align-items: center; gap: 8px"><span style="width: 22px; border-top: 3px solid {TEAL}"></span>ค่าจริง</span></div>'
        chart = card(card_head('ความคืบหน้าเทียบเป้าหมาย') + tips + f'<div class="lgtip" data-tip="ปี 2026&#10;ค่าจริง: {av}&#10;เป้าหมายปี {y1}: {v2}">{svg}</div>', 'gap: 14px; padding: 24px')
        blocks += ifv('gs_sel', code, f'<div style="display: flex; flex-direction: column; gap: 16px">{kp}{chart}</div>')
    return page('gs_0', band([('แดชบอร์ด', None), ('เป้าหมาย', 'gs_1')], 0) + '\n' + body(tools, note, blocks))

def goal_list():
    tools = f'<div style="display: flex; gap: 12px; align-items: center">{SEARCH}<span style="flex: 1"></span>{btn("เพิ่มเป้าหมาย", click="{{ lgNav.gs_new }}")}</div>'
    rows = [g[:10] + (status_chip(g[10]),) for g in GOALS]
    return page('gs_1', band([('แดชบอร์ด', 'gs_0'), ('เป้าหมาย', None)], 1) + '\n' + body(tools, table(['ID', 'อัปเดตล่าสุด', 'ชื่อเป้าหมาย', 'วิธีการ', 'มาตรฐาน', 'ขอบเขต', 'ปีเริ่มต้น', 'ปีเป้าหมาย', 'เป้าหมายการลด', 'ลดได้ถึงปัจจุบัน', 'สถานะ'], rows, ['left'] * 8 + ['right', 'right', 'center'], cb=True), pager(12, '1–4 จาก 4')))

def goal_new():
    plan = card('<strong style="font-weight: 600">แผนการตั้งค่า (ตัวอย่างจากระบบ)</strong>' + table(['ปี', 'เป้าหมาย (tCO₂e)', 'ลดสะสม'], [('2025 (ปีฐาน)', '18.40', '0%'), ('2026', '16.85', '8.4%'), ('2027', '15.31', '16.8%'), ('2028', '13.76', '25.2%'), ('2029', '12.22', '33.6%'), ('2030', '10.67', '42.0%')], ['left', 'right', 'right']), 'gap: 12px; padding: 18px')
    fl = FLAG('gs_plan', False)
    form = grid2(field('ประเภท', dsel('gn_type', ['องค์กร', 'องค์กรย่อย']), True), '<span></span>', field('ชื่อเป้าหมาย', inp('ชื่อเป้าหมาย'), True), field('มาตรฐาน', inp(val='GHG Protocol', dis=True), True), field('วิธีการ', dsel('gn_meth', ['ปีฐาน (Base Year)', 'Baseline'], 'เลือกวิธีการ'), True), field('ขอบเขต', dsel('gn_scope', ['ขอบเขต 1-2', 'ขอบเขต 1-3', 'ขอบเขต 3'], 'เลือกขอบเขต'), True), field('หน่วย', inp(val='tCO₂e (ค่าเริ่มต้น)', dis=True), True), f'<div style="display: flex; align-items: flex-end; justify-content: flex-end"><button class="lgbtn2" onClick="{{{{ lgT.{fl} }}}}">ดูแผนการตั้งค่า</button></div>')
    foot = f'<div style="display: flex; justify-content: space-between">{btn2("ย้อนกลับ", "{{ lgNav.gs_1 }}")}{btn("บันทึก", icon="", click=TOAST("gs_save", "บันทึกเป้าหมายแล้ว (ต้นแบบ: ไม่ได้บันทึกจริง)"))}</div>'
    return page('gs_new', band([('แดชบอร์ด', 'gs_0'), ('เป้าหมาย', 'gs_1')], 1) + '\n' + body(backlink('เพิ่มเป้าหมายใหม่', 'gs_1'), card(form + f'<sc-if value="{{{{ lgF.{fl} }}}}" hint-placeholder-val="{{{{ false }}}}">{plan}</sc-if>', 'gap: 18px; padding: 24px'), foot))

# ---------------------------------------------------------------- reports
def rep_page(key, idx, rows, rng):
    tools = f'<div style="display: flex; gap: 12px; align-items: center">{SEARCH}<span style="flex: 1"></span>{btn("สร้างรายงาน", icon=UPL, click=OPEN("gen_" + key))}</div>'
    rr = []
    for r in rows:
        acts = r[7].replace(XLS, f'<button class="lgib lgtip" data-tip="ดาวน์โหลด Excel" onClick="{TOAST("dlx_" + r[0], "กำลังดาวน์โหลด " + r[2] + ".xlsx")}">{XLS}</button>').replace(PDF, f'<button class="lgib lgtip" data-tip="ดาวน์โหลด Word" onClick="{TOAST("dlw_" + r[0], "กำลังดาวน์โหลด " + r[2] + ".docx")}">{PDF}</button>')
        rr.append(r[:7] + (acts,))
    return page(key, band([('คาร์บอนฟุตพริ้นท์องค์กร', None if idx == 0 else 'rp_0'), ('สรุป', None if idx == 1 else 'rp_1')], idx) + '\n' + body(tools, table(['ID', 'ช่วงเวลารายงาน', 'ชื่อรายงาน', 'ประเภทรายงาน', 'จำนวนดาวน์โหลด', 'ดาวน์โหลดล่าสุดโดย', 'สร้างโดย', ''], rr, ['left'] * 7 + ['right']), pager(50, rng)))

def report_modals():
    fmt = f'<div class="lgfg"><label class="lgfmt on"><span class="lgfi" style="background: #2E7D4F">▦</span><span style="flex: 1"><strong>Excel</strong><br><span style="font-size: 12px; color: #818181">.xlsx</span></span><span style="color: {TEAL}">●</span></label><label class="lgfmt"><span class="lgfi" style="background: #2D5DA8">▤</span><span style="flex: 1"><strong>Word</strong><br><span style="font-size: 12px; color: #818181">.docx</span></span><span style="color: #BDBDBD">○</span></label></div>'
    up = lambda l: field(l + ' (ไม่บังคับ)', f'<span style="display: flex; align-items: center; gap: 12px"><button class="lgbtn2" onClick="{TOAST("up_" + str(abs(hash(l)) % 997), "แนบรูปแล้ว")}">อัปโหลด</button><span style="font-size: 12px; color: #818181">JPG, JPEG, PNG ขนาดไม่เกิน 5 MB</span></span>', False, True)
    tgo = field('รูปแบบรายงาน', fmt, True, True) + grid2(field('ชื่อรายงาน', inp('ชื่อรายงาน'), True), field('องค์กรย่อย', f'<span class="lgin" style="display: flex; gap: 6px; align-items: center"><span class="chip">Locarb Banking HQ ⊗</span><span class="chip">สาขาโล-คาร์บ ⊗</span>+1</span>', True), field('วันที่เริ่มต้น', inp('MM/YYYY', '01/2026'), True), field('วันที่สิ้นสุด', inp('MM/YYYY', '12/2026'), True), field('ช่วงปีฐานเริ่มต้น (ไม่บังคับ)', inp('MM/YYYY')), field('ช่วงปีฐานสิ้นสุด (ไม่บังคับ)', inp('MM/YYYY')), field('สถานะ', dsel('rg_st', ['อนุมัติ, รอดำเนินการ, แบบร่าง', 'อนุมัติเท่านั้น']), True), field('ที่ตั้งสำหรับติดต่อ (ไม่บังคับ)', inp(val='Locarb Banking')), field('ผลผลิต (ไม่บังคับ)', inp('ผลผลิต')), field('ผลผลิตปีฐาน (ไม่บังคับ)', inp('ผลผลิตปีฐาน')), field('หน่วย (ไม่บังคับ)', inp('หน่วย'), False, True), up('โลโก้องค์กร'), up('แผนที่องค์กร'), up('แผนผังองค์กร'))
    summ = grid2(field('ชื่อรายงาน', inp('ชื่อรายงาน'), True, True), field('องค์กรย่อย', f'<span class="lgin" style="display: flex; gap: 6px; align-items: center"><span class="chip">Locarb Banking HQ ⊗</span><span class="chip">สาขาโล-คาร์บ ⊗</span>+1</span>', True, True), field('วันที่เริ่มต้น', inp('MM/YYYY', '01/2026'), True), field('วันที่สิ้นสุด', inp('MM/YYYY', '12/2026'), True))
    return modal('gen_rp_0', 'สร้างรายงาน', tgo, 900, btn('สร้างรายงาน', icon='', click=TOAST('gen_tgo', 'ระบบกำลังจัดทำรายงานของคุณ โปรดรอสักครู่และสามารถดาวน์โหลดไฟล์ได้ในภายหลัง'))) + modal('gen_rp_1', 'สร้างรายงาน', summ, 720, btn('สร้างรายงาน', icon='', click=TOAST('gen_sum', 'ระบบกำลังจัดทำรายงานของคุณ โปรดรอสักครู่และสามารถดาวน์โหลดไฟล์ได้ในภายหลัง')))

# ---------------------------------------------------------------- financed emissions

def fe_band(i, link=False):
    keys = ['fe_0', 'fe_1', 'fe_2']
    return band([(l, (k if (j != i or link) else None)) for j, (l, k) in enumerate(zip(['แดชบอร์ด', 'ผู้กู้', 'รายงาน'], keys))], i, icons=FEI)
def fe_dash():
    f = card(f'''<div style="display: flex; flex-wrap: wrap; gap: 12px; align-items: center">
  {fld('ปีที่รายงาน', CAL + selx('fe_year', [('2025', '2025'), ('2024', '2024')]), '160px')}
  {fld('ประเภทสินทรัพย์', selx('fe_ac', [('all', 'ทั้งหมด'), ('bl', 'สินเชื่อธุรกิจ'), ('le', 'หุ้นและหุ้นกู้จดทะเบียน'), ('pf', 'สินเชื่อโครงการ')]), '170px')}
  {fld('ภาคธุรกิจ', selx('fe_sec', [('all', 'ทั้งหมด'), ('a', 'เกษตรกรรม ป่าไม้ และประมง'), ('c', 'การผลิต')]), '200px')}
  {fld('สถานะการจดทะเบียน', selx('fe_ls', [('all', 'ทั้งหมด'), ('l', 'จดทะเบียน'), ('u', 'ไม่จดทะเบียน')]), '200px')}
  {fld('ระดับคะแนนคุณภาพข้อมูล (DQS)', selx('fe_dqs', [('all', 'ทั้งหมด')] + [(str(i), 'คะแนน ' + str(i)) for i in range(1, 6)]), '230px')}
  <button class="lglink" onClick="{TOAST('fe_reset', 'รีเซ็ตตัวกรองแล้ว')}">รีเซ็ต</button>
  <button class="lgexp" style="background: {FE}; width: 44px" onClick="{TOAST('fe_export', 'กำลังส่งออกแดชบอร์ดการปล่อยจากการลงทุน')}" aria-label="ดาวน์โหลด"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M12 4v11M8 11l4 4 4-4M4 20h16"></path></svg></button>
</div>''', 'padding: 14px 18px')
    sub = '<span style="font-size: 13px; color: #5B5B5B">สินเชื่อ 43 รายการ · ยอดคงค้างรวม 16.6B บาท</span>'
    intsel = '<span style="font-size: 12px; display: inline-flex; align-items: center; gap: 4px">ต่อ ' + selu('fe_int', [('out', 'ยอดคงค้าง'), ('rev', 'รายได้'), ('eq', 'ส่วนของผู้ถือหุ้น'), ('evic', 'EVIC')]) + '</span>'
    intv = ifv('fe_int', 'out', '0.31') + ifv('fe_int', 'rev', '0.02') + ifv('fe_int', 'eq', '0.04') + ifv('fe_int', 'evic', '0.03')
    kp = f'''<div class="lggrid3">
  {fe_kpi('การปล่อยจากการลงทุน', '5,086.95', 'tCO₂e', '#E3F5EF', FE, 'M12 3c5 2 7 6 7 10a7 7 0 0 1-14 0c0-4 2-8 7-10z')}
  {fe_kpi('ยอดคงค้าง', '16.6B', 'บาท', '#FFF1DC', '#E8912D', 'M4 6h16v12H4zM8 12h8')}
  {fe_kpi('ความเข้มข้น', intv, 'tCO₂e / ล้านบาท', '#F1E8FB', PUR, 'M4 20h16M7 16v-5M12 16V8M17 16v-8', intsel)}
</div>'''
    ac = card(card_head('การปล่อยตามประเภทสินทรัพย์') + f'<div class="lgtip" data-tip="สินเชื่อธุรกิจ 4,851.44 tCO₂e (95.37%)&#10;หุ้นและหุ้นกู้จดทะเบียน 143.51 tCO₂e (2.82%)&#10;สินเชื่อโครงการ 92 tCO₂e (1.81%)" style="display: flex; justify-content: center; padding: 8px 0">{donut([(FE, 95.37), (NAVY, 2.82), ("#4A3FD1", 1.81)], "5,086.95", size=240, hole=0.38)}</div>' + legrow(FE, 'สินเชื่อธุรกิจ', '4,851.44 tCO₂e', '(95.37%)') + legrow(NAVY, 'หุ้นและหุ้นกู้จดทะเบียน', '143.51 tCO₂e', '(2.82%)') + legrow('#4A3FD1', 'สินเชื่อโครงการ', '92 tCO₂e', '(1.81%)') + '<p style="margin: 0; font-size: 12px; color: #5B5B5B; line-height: 1.6">จัดกลุ่มการปล่อยก๊าซเรือนกระจกตามประเภทสินทรัพย์ ตามเกณฑ์และวิธีคำนวณของมาตรฐาน PCAF (Partnership for Carbon Accounting Financials)</p>', 'gap: 10px; padding: 22px')
    dqs = card(card_head('คะแนนคุณภาพข้อมูล') + f'<div style="display: flex; height: 34px; border-radius: 4px; overflow: hidden"><span class="lgtip" data-tip="คะแนน 2: 37 สินเชื่อ (98.72%)" style="width: 98.72%; background: #4A9BE0; color: #FFFFFF; font-size: 12px; display: flex; align-items: center; justify-content: center">98.72%</span><span class="lgtip" data-tip="คะแนน 4: 1 สินเชื่อ (1.28%)" style="width: 1.28%; background: #E8742D"></span></div>' + legrow(FE, 'คะแนน 1', '0', '(0%)') + legrow('#4A9BE0', 'คะแนน 2', '37', '(98.72%)') + legrow('#E8742D', 'คะแนน 4 · ประมาณการ (รายได้)', '1', '(1.28%)') + legrow('#9E9E9E', 'ไม่นำมาคำนวณ', '5', '(0%)'), 'gap: 10px; padding: 22px')
    cov = card(card_head('การเปิดเผยความครอบคลุม') + f'<div style="display: flex; height: 34px; border-radius: 4px; overflow: hidden"><span class="lgtip" data-tip="นำมาคำนวณ 38 สินเชื่อ (100%)" style="width: 100%; background: {FE}; color: #FFFFFF; font-size: 12px; display: flex; align-items: center; justify-content: center">100%</span></div>' + legrow(FE, 'นำมาคำนวณ', '38', '(100%)') + legrow('#9E9E9E', 'ไม่นำมาคำนวณ — ไม่มีข้อมูล ณ วันรายงาน', '5', '(0%)'), 'gap: 10px; padding: 22px')
    sectors = [('เกษตรกรรม ป่าไม้ และประมง', 4567.82, 21.5), ('การผลิต', 406.92, 0.03), ('ไฟฟ้า ก๊าซ ไอน้ำ', 34.53, 0.03), ('ก่อสร้าง', 13.28, 0.03), ('เหมืองแร่', 11.29, 0.03), ('ค้าส่งและค้าปลีก', 11.07, 0.03), ('ที่พักและอาหาร', 9.4, 0.03), ('น้ำประปา ของเสีย', 8.2, 0.03), ('ขนส่งและคลังสินค้า', 7.1, 0.03), ('อสังหาริมทรัพย์', 6.4, 0.03), ('ข้อมูลและการสื่อสาร', 5.9, 0.03), ('บริการสนับสนุน', 5.0, 0.03)]
    def cols(idx, mx, unit):
        return ''.join(f'<div style="flex: 1; display: flex; flex-direction: column; align-items: center; gap: 8px; min-width: 0"><div style="height: 220px; display: flex; align-items: flex-end; width: 100%; justify-content: center"><span class="lgtip" data-tip="{n}&#10;{v[idx]:,.2f} {unit}" style="width: 70%; max-width: 58px; height: {max(1, v[idx] / mx * 220):.0f}px; background: {FE}"></span></div><span style="font-size: 11px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; max-width: 100%" title="{n}">{n}</span></div>' for n, *v in sectors)
    def chart(idx, mx, ticks, unit):
        yt = ''.join(f'<span style="position: absolute; right: 0; bottom: {v / mx * 220 + 24:.0f}px; transform: translateY(50%); font-size: 11px">{v:,}</span>' for v in ticks)
        return f'<div style="display: flex; gap: 10px"><div style="position: relative; width: 44px; flex: 0 0 44px"><span style="position: absolute; top: -16px; right: 0; font-size: 12px">{unit.split(" ")[0]}</span>{yt}</div><div style="flex: 1; display: flex; gap: 4px; border-left: 1px solid #E6E6E6; border-bottom: 1px solid #E6E6E6; padding-left: 6px">{cols(idx, mx, unit)}</div></div>'
    META['sels']['fe_sv'] = 'fe'
    tog = f'<span style="display: inline-flex; border: 1px solid #DADADA; border-radius: 6px; overflow: hidden; font-size: 13px"><button class="lgseg" onClick="{{{{ lgSet.fe_sv__fe }}}}" style="background: {{{{ lgOnBg.fe_sv__fe }}}}; color: {{{{ lgOnFg.fe_sv__fe }}}}">การปล่อยจากการลงทุน</button><button class="lgseg" onClick="{{{{ lgSet.fe_sv__int }}}}" style="background: {{{{ lgOnBg.fe_sv__int }}}}; color: {{{{ lgOnFg.fe_sv__int }}}}">ความเข้มข้น</button></span>'
    sec = card(card_head('การปล่อยตามภาคธุรกิจ', tog) + ifv('fe_sv', 'fe', chart(0, 5000, [0, 1000, 2000, 3000, 4000, 5000], 'tCO₂e')) + ifv('fe_sv', 'int', chart(1, 25, [0, 5, 10, 15, 20, 25], 'tCO₂e / ล้านบาท')) + '<p style="margin: 0; font-size: 13px; color: #5B5B5B">ภาคเกษตรกรรม ป่าไม้ และประมง มีการปล่อยสูงที่สุด · 3 ภาคแรกรวมกัน 98.5% ของทั้งหมด</p>', 'gap: 14px; padding: 22px')
    return page('fe_0', fe_band(0) + '\n' + body(f, sub, kp, f'<div class="lggrid2" style="align-items: start">{ac}<div style="display: flex; flex-direction: column; gap: 18px">{dqs}{cov}</div></div>', sec, pad='18px 40px 40px'), grey=True)

BORR_ALL = [('A - เกษตรกรรม ป่าไม้ และประมง', 2, [('LO-CARB', '0-1055-64164-19-9', '0', '—', False), ('Udon Agro Co.', '0105000020005', '1', '3,761.73 tCO₂e', True)]),
            ('B - เหมืองแร่และเหมืองหิน', 2, [('Saraburi Stone Co.', '0105000015001', '1', '1,330.62 tCO₂e', True), ('Songkhla Energy PCL', '0105000021001', '1', '5.65 tCO₂e', True)]),
            ('C - การผลิต', 17, [('Bangkok Foods Co.', '0105000002007', '2', '4.44 tCO₂e', True), ('Chiangmai Ceramics Co.', '0105000006002', '5', '30.72 tCO₂e', True), ('Eastern Seaboard Refinery PCL', '0105000023004', '1', '29.17 tCO₂e', True), ('Gulf Petrochem PCL', '0105000007009', '1', '8.02 tCO₂e', True), ('Hatyai Rubber PCL', '0105000014005', '1', '1,510.89 tCO₂e', True), ('Isan Sugar Co.', '0105000012002', '1', '—', True), ('Korat Textiles Co.', '0105000013009', '1', '54.17 tCO₂e', True), ('Lampang Glass Co.', '0105000017004', '1', '64.32 tCO₂e', True), ('Map Ta Phut Chemicals PCL', '0105000019007', '1', '15.31 tCO₂e', True), ('Map Ta Phut Petrochemical PCL', '0105000033000', '12', '65.54 tCO₂e', True), ('Mekong Paper Mill Co.', '0105000010000', '1', '4.01 tCO₂e', True), ('Nan Furniture Co.', '0105000022008', '1', '—', True), ('Northern Cement Ltd.', '0105000004000', '1', '12.76 tCO₂e', True), ('Rayong Olefins PCL', '0105000025007', '1', '18.23 tCO₂e', True), ('Rayong Plastics Co.', '0105000009001', '1', '50.78 tCO₂e', True), ('Siam Steelworks PCL', '0105000001001', '1', '18.23 tCO₂e', True), ('Trat Seafood Co.', '0105000016008', '1', '5.10 tCO₂e', True)]),
            ('D - ไฟฟ้า ก๊าซ ไอน้ำ และระบบปรับอากาศ', 2, [('Solar Grid Project SPV', '0105000008005', '1', '10.21 tCO₂e', True), ('Sriracha Power PCL', '0105000026003', '1', '18.23 tCO₂e', True)])]
def fe_subtabs(i, a, b, ka, kb):
    return f'<div style="display: flex; gap: 22px; border-bottom: 1px solid #E0E0E0; font-size: 14px">' + ''.join(f'<button class="lgsub" onClick="{{{{ lgNav.{k} }}}}" style="color: {TEAL if j == i else "#5B5B5B"}; border-bottom: 2px solid {TEAL if j == i else "transparent"}; font-weight: {500 if j == i else 400}">{l}</button>' for j, (l, k) in enumerate([(a, ka), (b, kb)])) + '</div>'
def fe_borrowers():
    head = f'<div style="display: flex; align-items: center; gap: 12px; flex-wrap: wrap"><strong style="flex: 1; font-size: 16px; font-weight: 600">ภาพรวมพอร์ตสินเชื่อ ปีที่รายงาน 2025</strong><span style="font-size: 13px">ปีที่รายงาน</span>{fld("", CAL + selx("fb_year", [("2025", "2025"), ("2024", "2024")]), "130px")}</div>'
    kp = f'''<div class="lggrid4">
  {fe_kpi('ผู้กู้ทั้งหมด', '34', '', '#E3F5EF', FE, 'M9 11a4 4 0 1 0 0-8 4 4 0 0 0 0 8zM2 21v-1a6 6 0 0 1 12 0v1')}
  {fe_kpi('ยอดคงค้างรวม', '16.6B', 'บาท', '#E6EEFB', '#2D5DA8', 'M4 7h16v12H4zM9 7V5h6v2')}
  {fe_kpi('การปล่อยจากการลงทุนรวม', '5,086.95', 'tCO₂e', '#FFF1DC', '#E8912D', 'M5 5h14v14H5zM9 12h6')}
  {fe_kpi('คะแนนคุณภาพข้อมูลเฉลี่ย', '2.03', '', '#FCE6EE', '#D6457A', 'M6 20V12M12 20V6M18 20v-9')}
</div>'''
    tools = f'<div style="display: flex; flex-wrap: wrap; gap: 10px; align-items: center"><span class="lgsbox" style="width: 240px; justify-content: flex-start; gap: 8px; padding: 0 10px"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#9E9E9E" stroke-width="1.8" aria-hidden="true"><circle cx="11" cy="11" r="7"></circle><path d="M20 20l-3.5-3.5"></path></svg><input placeholder="ค้นหาจากชื่อหรือเลขผู้เสียภาษี" style="border: 0; outline: 0; font: inherit; font-size: 13px; min-width: 0; flex: 1"></span><div class="lgf" style="flex: 0 0 160px; height: 38px">{selx("fb_sec", [("", "ภาคธุรกิจ"), ("a", "A - เกษตรกรรม"), ("b", "B - เหมืองแร่"), ("c", "C - การผลิต")])}</div><div class="lgf" style="flex: 0 0 160px; height: 38px">{selx("fb_type", [("", "ประเภทผู้กู้"), ("le", "นิติบุคคล"), ("in", "บุคคลธรรมดา")])}</div><div class="lgf" style="flex: 0 0 160px; height: 38px">{selx("fb_st", [("", "สถานะผู้กู้"), ("a", "ใช้งาน"), ("i", "ไม่ใช้งาน")])}</div><span style="flex: 1"></span><button class="lgbtn2" onClick="{TOAST("fb_reset", "รีเซ็ตตัวกรองแล้ว")}">รีเซ็ต</button>{btn("เพิ่มผู้กู้", icon="<span style='font-size: 18px'>+</span>", color=FE, click=OPEN("fe_addb"))}</div>'
    trs = ''
    for gi, (grp, cnt, rows) in enumerate(BORR_ALL):
        fl = FLAG('fbg_' + str(gi), True)
        trs += f'<tr class="lggrp" onClick="{{{{ lgT.{fl} }}}}"><td colspan="7"><span style="display: inline-block; transform: rotate({{{{ lgRot0.{fl} }}}})">⌄</span> &nbsp;{grp}<span style="float: right; background: rgba(255,255,255,0.25); padding: 1px 8px; border-radius: 6px; font-size: 12px">{cnt}</span></td></tr>'
        inner = ''
        for n, tax, l, e, act in rows:
            st = f'<span style="color: {TEAL}">● ใช้งาน</span>' if act else '<span style="color: #9E9E9E">● ไม่ใช้งาน</span>'
            view = '{{ lgNav.fe_bd }}' if n == 'Udon Agro Co.' else TOAST('fbv_' + str(abs(hash(n)) % 9973), 'ต้นแบบนี้เปิดรายละเอียดได้ที่ Udon Agro Co.')
            inner += f'<tr><td>{n}</td><td>{tax}</td><td>นิติบุคคล</td><td>{l}</td><td>{e}</td><td>{st}</td><td style="text-align: center"><button class="lgib lgtip" data-tip="ดูรายละเอียด" onClick="{view}">{EYE}</button></td></tr>'
        trs += f'<sc-if value="{{{{ lgF.{fl} }}}}" hint-placeholder-val="{{{{ true }}}}">{inner}</sc-if>'
    tbl = f'<div class="lgtw"><table class="lgtb"><thead><tr><th>ผู้กู้ ⇅</th><th>เลขประจำตัวผู้เสียภาษี ⇅</th><th>ประเภทผู้กู้ ⇅</th><th>สินเชื่อที่ใช้งาน ⇅</th><th>การปล่อยจากการลงทุนรวม ⇅</th><th>สถานะผู้กู้ ⇅</th><th style="text-align: center">การดำเนินการ</th></tr></thead><tbody>{trs}</tbody></table></div>'
    return page('fe_1', fe_band(1) + '\n' + body(fe_subtabs(0, 'ภาพรวม', 'สินเชื่อทั้งหมด', 'fe_1', 'fe_1b'), head, kp, card(tools + tbl + pager(50, '1–34 จาก 34'), 'gap: 14px; padding: 18px'), pad='18px 40px 40px'), grey=True)

LOANS = [('LL-0202-9388', 'Chiangmai Ceramics Co.', 'le', '1,000,000', '500,000', '01 ต.ค. 2026', '7.68', '4'), ('PJ-0000-0001', 'Chiangmai Ceramics Co.', 'bl', '1,000,000', '500,000', '01 ม.ค. 2025', '7.68', '4'), ('CN-0001-2220', 'Chiangmai Ceramics Co.', 'bl', '1,000,000', '500,000', '01 ต.ค. 2026', '7.68', '4'), ('MR-0001-2222', 'Chiangmai Ceramics Co.', 'bl', '1,000,000', '500,000', '19 ต.ค. 2026', '7.68', '4'), ('SL-0320-1000', 'Bangkok Foods Co.', 'bl', '3,000,000', '2,800,000', '19 ต.ค. 2026', '0.07', '2'), ('B39-L1', 'Krungthon Car Leasing Co.', 'bl', '180,000,000', '126,000,000', '10 ก.ย. 2021', '3.28', '2'), ('B38-L1', 'Isan Digital Broadcasting Co.', 'bl', '240,000,000', '168,000,000', '10 ส.ค. 2021', '4.37', '2'), ('B37-L1', 'Riverside Estates PCL', 'le', '320,000,000', '224,000,000', '10 ก.ค. 2021', '5.83', '2'), ('B36-L1', 'Mae Klong Water Utilities Co.', 'bl', '400,000,000', '280,000,000', '10 มิ.ย. 2021', '7.29', '2'), ('B35-L1', 'Lanna Wholesale Co.', 'bl', '500,000,000', '350,000,000', '10 พ.ค. 2021', '9.11', '2')]
def fe_loans():
    tools = f'<div style="display: flex; flex-wrap: wrap; gap: 10px; align-items: center"><span class="lgsbox" style="flex: 1 1 260px; justify-content: flex-start; gap: 8px; padding: 0 10px"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#9E9E9E" stroke-width="1.8" aria-hidden="true"><circle cx="11" cy="11" r="7"></circle><path d="M20 20l-3.5-3.5"></path></svg><input placeholder="ค้นหาเลขอ้างอิงสินเชื่อหรือผู้กู้..." style="border: 0; outline: 0; font: inherit; font-size: 13px; flex: 1; min-width: 0"></span>{fld("ประเภทสินทรัพย์", selx("fl_ac", [("all", "ทั้งหมด"), ("bl", "สินเชื่อธุรกิจ"), ("le", "หุ้นและหุ้นกู้จดทะเบียน")]), "160px")}{fld("สถานะ", selx("fl_st", [("all", "ทั้งหมด"), ("a", "ใช้งาน")]), "140px")}{fld("ผู้กู้", selx("fl_b", [("all", "ทั้งหมด"), ("c", "Chiangmai Ceramics Co."), ("b", "Bangkok Foods Co.")]), "160px")}{btn("เพิ่มสินเชื่อ", icon="<span style='font-size: 18px'>+</span>", color=FE, click=OPEN("fe_addloan"))}</div>'
    chip = lambda a: '<span style="font-size: 11px; padding: 3px 8px; border-radius: 6px; background: #EFE3FB; color: #7B3FC4">หุ้นและหุ้นกู้จดทะเบียน</span>' if a == 'le' else '<span style="font-size: 11px; padding: 3px 8px; border-radius: 6px; background: #E3F5EF; color: #0B7A6D">สินเชื่อธุรกิจ</span>'
    dq = lambda d: f'<span style="display: inline-flex; align-items: center; gap: 6px"><span style="width: 20px; height: 20px; border-radius: 999px; background: {"#A0742B" if d == "4" else "#F4B13E"}; color: #FFFFFF; font-size: 11px; display: inline-flex; align-items: center; justify-content: center">{d}</span>{"<span style=\"font-size: 11px; color: #818181\">ประมาณการ</span>" if d == "4" else ""}</span>'
    rows = [(r, b, chip(a), p, o, d, status_chip('ใช้งาน'), t, dq(q)) for r, b, a, p, o, d, t, q in LOANS]
    return page('fe_1b', fe_band(1, True) + '\n' + body(fe_subtabs(1, 'ภาพรวม', 'สินเชื่อทั้งหมด', 'fe_1', 'fe_1b'), card(tools + table(['เลขอ้างอิงสินเชื่อ', 'ผู้กู้', 'ประเภทสินทรัพย์', 'เงินต้น (บาท)', 'ยอดคงค้าง (บาท)', 'วันที่เริ่มสินเชื่อ', 'สถานะ', '2026 tCO₂e', 'DQS'], rows, ['left', 'left', 'left', 'right', 'right', 'left', 'left', 'right', 'center']) + pager(10, '1 ถึง 10'), 'gap: 14px; padding: 18px'), pad='18px 40px 40px'), grey=True)

def fe_borrower_detail():
    tabs_def = [('sum', 'สรุป'), ('loans', 'สินเชื่อที่เชื่อมโยง (1)'), ('fin', 'ข้อมูลทางการเงิน'), ('em', 'การปล่อย')]
    META['sels']['bd_tab'] = 'sum'
    tabs = '<div style="display: flex; gap: 22px; border-bottom: 1px solid #E0E0E0; font-size: 14px">' + ''.join(f'<button class="lgsub" onClick="{{{{ lgSet.bd_tab__{k} }}}}" style="color: {{{{ lgOnTx.bd_tab__{k} }}}}; border-bottom: 2px solid {{{{ lgOnBd.bd_tab__{k} }}}}">{l}</button>' for k, l in tabs_def) + '</div>'
    hdr = f'''<div style="display: flex; flex-wrap: wrap; gap: 10px; align-items: center"><strong style="font-size: 20px; font-weight: 600">Udon Agro Co.</strong><span style="font-size: 12px; padding: 2px 10px; border-radius: 999px; background: #E3F5EF; color: #0B7A6D">● ใช้งาน</span><span style="font-size: 12px; padding: 2px 10px; border-radius: 6px; background: #EDEDED; color: #5B5B5B">ไม่จดทะเบียน</span><span style="flex: 1"></span><button class="lgbtn2" onClick="{OPEN('fe_editb')}">✎ แก้ไข</button></div>
<div style="display: flex; flex-wrap: wrap; gap: 6px 18px; font-size: 13px; color: #5B5B5B"><span>เลขผู้เสียภาษี: 0105000020005</span><span>ประเภทผู้กู้: นิติบุคคล</span><span>ภาคธุรกิจ: A - เกษตรกรรม ป่าไม้ และประมง</span><span>ISIC: A011310 · การปลูกผักและแตง พืชราก และหัว</span></div>'''
    kp = '<div class="lggrid5" style="grid-template-columns: repeat(auto-fit, minmax(180px, 1fr))">' + ''.join(card(f'<span style="font-size: 13px">{k}</span><strong style="font-size: 20px; font-weight: 600">{v}</strong>', 'gap: 6px; padding: 16px 18px') for k, v in [('เงินต้น (บาท)', '250.0 M บาท'), ('ยอดคงค้าง', '175.0 M บาท'), ('สินเชื่อที่ใช้งาน', '1'), ('การปล่อยจากการลงทุน', '3,761.73 tCO₂e'), ('คะแนนคุณภาพข้อมูลเฉลี่ย', '4.0')]) + '</div>'
    years = [2022, 2023, 2024, 2025, 2026]; fev = [0, 0, 0, 4560, 3761.73]
    tb = ''.join(f'<div style="flex: 1; display: flex; flex-direction: column; align-items: center; justify-content: flex-end; gap: 6px; height: 200px"><span class="lgtip" data-tip="ปี {y}&#10;การปล่อยจากการลงทุน: {v:,.2f} tCO₂e&#10;ความเข้มข้น: {21.49 if v else 0} tCO₂e/ล้านบาท" style="width: 46px; height: {v / 8000 * 170:.0f}px; background: #4A9BE0"></span><span style="font-size: 12px">{y}</span></div>' for y, v in zip(years, fev))
    trend = card(card_head('แนวโน้มการปล่อยจากการลงทุน', selu('bd_years', [('5', '5 ปี'), ('3', '3 ปี')])) + f'<div style="display: flex; gap: 8px; border-bottom: 1px solid #E0E0E0">{tb}</div><div style="display: flex; gap: 18px; justify-content: center; font-size: 12px"><span>▇ การปล่อยจากการลงทุน (tCO₂e)</span><span>─●─ ความเข้มข้น (tCO₂e/ล้านบาท)</span></div>', 'gap: 12px; padding: 20px')
    byac = card(card_head('การปล่อยจากการลงทุนตามประเภทสินทรัพย์') + ''.join(f'<div style="display: flex; align-items: center; gap: 12px; font-size: 13px; padding: 6px 0"><span style="flex: 0 0 160px">{n}</span><span style="flex: 1; height: 8px; background: #F2F2F2"><span style="display: block; height: 100%; width: {p}%; background: {FE}"></span></span><strong style="width: 120px; text-align: right">{v} tCO₂e</strong><span style="width: 50px; color: #9E9E9E">({p}%)</span></div>' for n, v, p in [('สินเชื่อธุรกิจ', '3,761.73', 100), ('หุ้นและหุ้นกู้จดทะเบียน', '0', 0), ('สินเชื่อโครงการ', '0', 0)]), 'gap: 10px; padding: 20px')
    lb_years = [2021, 2022, 2023, 2024, 2025, 2026]; outs = [0, 0, 0, 0, 215, 175]
    lb = ''.join(f'<div style="flex: 1; display: flex; flex-direction: column; align-items: center; justify-content: flex-end; gap: 6px; height: 220px"><div class="lgtip" data-tip="ปี {y}&#10;เงินต้น: 250 M บาท&#10;ยอดคงค้าง: {o} M บาท" style="position: relative; width: 52px; height: {250 / 300 * 180:.0f}px; background: #DCE5FA">{f"<span style=\"position: absolute; left: 0; right: 0; bottom: 0; height: {o / 250 * 100:.0f}%; background: {NAVY}\"></span>" if o else ""}</div><span style="font-size: 12px">{y}</span></div>' for y, o in zip(lb_years, outs))
    loanbal = card(card_head('ยอดสินเชื่อ') + f'<div style="display: flex; gap: 8px; border-bottom: 1px solid #E0E0E0">{lb}</div><div style="display: flex; gap: 18px; justify-content: center; font-size: 12px"><span><span style="display: inline-block; width: 10px; height: 10px; background: #DCE5FA"></span> เงินต้น (M บาท)</span><span><span style="display: inline-block; width: 10px; height: 10px; background: {NAVY}"></span> ยอดคงค้าง (M บาท)</span></div>', 'gap: 12px; padding: 20px')
    summ = f'{kp}<div class="lggrid2">{trend}{byac}</div>{loanbal}'
    loans = card(table(['เลขอ้างอิงสินเชื่อ', 'ประเภทสินทรัพย์', 'เงินต้น (บาท)', 'ยอดคงค้าง (บาท)', 'วันที่เริ่ม', 'สถานะ', '2026 tCO₂e', 'DQS'], [('UA-2021-0001', 'สินเชื่อธุรกิจ', '250,000,000', '175,000,000', '15 มี.ค. 2021', status_chip('ใช้งาน'), '3,761.73', '4')], ['left', 'left', 'right', 'right', 'left', 'left', 'right', 'center']), 'padding: 18px')
    fin = card(table(['ปีงบการเงิน', 'รายได้ (บาท)', 'ส่วนของผู้ถือหุ้น (บาท)', 'หนี้สินรวม (บาท)', 'EVIC (บาท)', 'แหล่งข้อมูล'], [('2025', '1,420,000,000', '610,000,000', '420,000,000', '—', 'งบการเงินที่ตรวจสอบแล้ว'), ('2024', '1,310,000,000', '585,000,000', '455,000,000', '—', 'งบการเงินที่ตรวจสอบแล้ว')], ['left', 'right', 'right', 'right', 'right', 'left']), 'padding: 18px')
    em = card(table(['ปี', 'ขอบเขต 1 (tCO₂e)', 'ขอบเขต 2 (tCO₂e)', 'วิธีได้มา', 'DQS'], [('2025', '—', '—', 'ประมาณการจากรายได้ × ค่าการปล่อยของอุตสาหกรรม', '4'), ('2024', '—', '—', 'ประมาณการจากรายได้ × ค่าการปล่อยของอุตสาหกรรม', '4')], ['left', 'right', 'right', 'left', 'center']), 'padding: 18px')
    content = ifv('bd_tab', 'sum', f'<div style="display: flex; flex-direction: column; gap: 16px">{summ}</div>') + ifv('bd_tab', 'loans', loans) + ifv('bd_tab', 'fin', fin) + ifv('bd_tab', 'em', em)
    return page('fe_bd', fe_band(1, True) + '\n' + body(f'<button class="lglink" onClick="{{{{ lgNav.fe_1 }}}}" style="align-self: flex-start; color: {NAVY}; font-weight: 600; font-size: 16px; padding: 0">← กลับไปหน้าผู้กู้</button>', hdr, tabs, content, pad='18px 40px 40px'), grey=True)

FE_SECTIONS = [
    ('การปล่อยจากการลงทุนแบบสัมบูรณ์', table(['ประเภทสินทรัพย์', 'สินเชื่อ', 'ยอดคงค้าง (บาท)', 'การปล่อย (tCO₂e)', '% ของทั้งหมด'], [('หุ้นและหุ้นกู้จดทะเบียน', '14', '5,505,300,000', '143.51', '2.82%'), ('สินเชื่อธุรกิจ', '22', '11,098,560,000', '4,851.44', '95.37%'), ('สินเชื่อโครงการ', '2', '9,800,000', '92', '1.81%'), ('<strong>รวม</strong>', '<strong>38</strong>', '<strong>16,613,660,000</strong>', '<strong>5,086.95</strong>', '<strong>100%</strong>')], ['left', 'right', 'right', 'right', 'right'])),
    ('ความเข้มข้นของการปล่อย', table(['ประเภทสินทรัพย์', 'ยอดคงค้าง (บาท)', 'การปล่อย (tCO₂e)', 'ต่อยอดคงค้าง', 'ต่อรายได้', 'ต่อส่วนผู้ถือหุ้น', 'ต่อ EVIC'], [('หุ้นและหุ้นกู้จดทะเบียน', '5,505,300,000', '143.51', '0.03', '0.02', '0.04', '0.03'), ('สินเชื่อธุรกิจ', '11,098,560,000', '4,851.44', '0.44', '0.02', '0.04', '0.03'), ('สินเชื่อโครงการ', '9,800,000', '92', '9.39', '—', '—', '—'), ('<strong>รวมถ่วงน้ำหนัก</strong>', '16,613,660,000', '5,086.95', '0.31', '0.02', '0.04', '0.03')], ['left'] + ['right'] * 6) + '<p style="margin: 0; font-size: 12px; color: #5B5B5B">ทุกคอลัมน์มีหน่วยเป็น tCO₂e ต่อล้านบาทของตัวเลขที่ปันส่วน สินเชื่อที่ไม่มีตัวเลขฐานของคอลัมน์ใดจะไม่ถูกนับในคอลัมน์นั้น</p>'),
    ('การเปิดเผยความครอบคลุม', '<div class="lggrid3">' + ''.join(card(f'<span style="font-size: 12px; color: #5B5B5B">{k}</span><strong style="font-size: 18px">{v}</strong>', 'padding: 14px; gap: 4px') for k, v in [('ความครอบคลุมตามจำนวน', '88.40%'), ('ความครอบคลุมตามยอดคงค้าง', '100%'), ('ห่างจากเป้า 80%', '+8.40 pp')]) + '</div>' + table(['เหตุผลที่ไม่นับ', 'สินเชื่อ', 'ยอดคงค้าง (บาท)', '% ของทั้งหมด'], [('ไม่มียอดคงค้าง', '5', '0', '0%')], ['left', 'right', 'right', 'right'])),
    ('คะแนนคุณภาพข้อมูล (DQS)', table(['ประเภทสินทรัพย์', 'DQS 1', 'DQS 2', 'DQS 3', 'DQS 4', 'DQS 5', 'ถ่วงน้ำหนัก'], [('พอร์ตรวม', '0%', '98.72%', '0%', '1.28%', '0%', '2.03')], ['left'] + ['right'] * 6) + '<p style="margin: 0; font-size: 13px">คะแนนคุณภาพข้อมูลถ่วงน้ำหนัก (DQS): <strong>2.03 / 5</strong></p>'),
    ('การปล่อยตามภาคธุรกิจ (ISIC)', table(['ภาคธุรกิจ', 'สินเชื่อ', 'ยอดคงค้าง (บาท)', 'การปล่อย (tCO₂e)', '% ของทั้งหมด'], [('เกษตรกรรม ป่าไม้ และประมง', '1', '212,500,000', '4,567.82', '89.79%'), ('การผลิต', '25', '12,091,660,000', '406.92', '8%'), ('ไฟฟ้า ก๊าซ ไอน้ำ และระบบปรับอากาศ', '2', '1,326,000,000', '34.53', '0.68%'), ('ก่อสร้าง', '1', '510,000,000', '13.28', '0.26%'), ('เหมืองแร่และเหมืองหิน', '2', '433,500,000', '11.29', '0.22%'), ('ค้าส่งและค้าปลีก', '1', '425,000,000', '11.07', '0.22%'), ('อื่น ๆ', '6', '1,615,000,000', '42.04', '0.83%'), ('<strong>รวม</strong>', '38', '16,613,660,000', '5,086.95', '100%')], ['left', 'right', 'right', 'right', 'right'])),
    ('วิธีการ', '<div style="font-size: 13px; line-height: 1.8"><p style="margin: 0 0 8px">รายงานนี้เป็นไปตาม PCAF มาตรฐานสากลที่ธนาคารใช้วัดก๊าซเรือนกระจกจากการปล่อยสินเชื่อ (ฉบับที่ 3 ธันวาคม 2022)</p><strong>สัดส่วนของธนาคาร</strong><p style="margin: 0 0 8px">สำหรับสินเชื่อแต่ละรายการ สัดส่วนของธนาคาร = ยอดคงค้าง ÷ มูลค่ารวมของผู้กู้ (บริษัทจดทะเบียนใช้ EVIC, บริษัทไม่จดทะเบียนใช้ส่วนของผู้ถือหุ้น + หนี้สิน, โครงการใช้ทุน + หนี้ของโครงการ)</p><strong>การปล่อยที่รายงาน (คะแนน 1–2)</strong><p style="margin: 0 0 8px">การปล่อยจากการลงทุน = สัดส่วนของธนาคาร × การปล่อยที่ผู้กู้รายงานเอง</p><strong>การประมาณการ (คะแนน 4–5)</strong><p style="margin: 0">ใช้เมื่อผู้กู้ไม่ได้รายงานการปล่อย โดยใช้อัตราการปล่อยเฉลี่ยของอุตสาหกรรม</p></div>'),
    ('ช่องว่างข้อมูล', table(['ผู้กู้', 'เลขอ้างอิงสินเชื่อ', 'ยอดคงค้าง (บาท)', 'เหตุผล'], [('Bangkok Foods Co.', 'SL-0320-1000', '0', 'ไม่มียอดคงค้าง'), ('Chiangmai Ceramics Co.', 'MR-0001-2222', '0', 'ไม่มียอดคงค้าง'), ('Chiangmai Ceramics Co.', 'CN-0001-2220', '0', 'ไม่มียอดคงค้าง'), ('Chiangmai Ceramics Co.', 'PJ-0000-0001', '0', 'ไม่มียอดคงค้าง'), ('Chiangmai Ceramics Co.', 'LL-0202-9388', '0', 'ไม่มียอดคงค้าง')], ['left', 'left', 'right', 'left']) + '<div style="padding: 10px 14px; background: #FFF8E6; color: #8A5A00; font-size: 13px; border-radius: 4px">สรุป: ไม่มียอดคงค้าง 5 รายการ · ยอดคงค้างที่ไม่นับรวม 0 บาท (0% ของพอร์ต)</div>'),
    ('เชิงอรรถ', '<ol style="margin: 0; padding-left: 18px; font-size: 13px; line-height: 1.8"><li>สินเชื่อ 2 รายการใช้ข้อมูลการปล่อยของปีก่อนหน้า (Y-1) เนื่องจากยังไม่มีข้อมูลปีที่รายงาน</li><li>ตัวเลขเป็นเงินบาท แปลงเป็นดอลลาร์ที่ 35.2258 บาทต่อดอลลาร์ (ค่าเฉลี่ยปี 2022 ของธนาคารแห่งประเทศไทย)</li></ol>')]
def fe_report():
    f = card(f'''<div style="display: flex; flex-wrap: wrap; gap: 16px; align-items: center">
  {fld('ปีที่รายงาน', selx('fr_year', [('2025', '2025'), ('2024', '2024')]), '160px')}
  {fld('ภาคธุรกิจ', selx('fr_sec', [('all', 'ทั้งหมด'), ('a', 'เกษตรกรรม ป่าไม้ และประมง'), ('c', 'การผลิต')]), '340px')}
  <div style="display: flex; flex-direction: column; gap: 4px"><span style="font-size: 11px; color: #5B5B5B">รูปแบบไฟล์</span><span style="display: flex; gap: 18px; font-size: 14px"><label class="lglg"><input type="checkbox" checked="{{{{ lgF.{FLAG('fr_xlsx')} }}}}" onChange="{{{{ lgT.fr_xlsx }}}}"><span class="cbk2"></span>Excel (.xlsx)</label><label class="lglg"><input type="checkbox" checked="{{{{ lgF.{FLAG('fr_pdf')} }}}}" onChange="{{{{ lgT.fr_pdf }}}}"><span class="cbk2"></span>PDF (.pdf)</label></span></div>
  <span style="flex: 1"></span>{btn("สร้างรายงาน", icon="", click=TOAST("fr_gen", "ระบบกำลังจัดทำรายงาน PCAF ปี 2025 · ดูไฟล์ได้ที่แท็บประวัติ"))}
</div>''', 'padding: 16px 18px')
    fl = FLAG('frs_1', True)
    cover = card(f'''<button class="lgsech" onClick="{{{{ lgT.{fl} }}}}"><span style="color: {TEAL}">ส่วนที่ 1</span><span style="color: #C4C4C4">|</span><strong style="flex: 1; font-weight: 500; text-align: left">ปก</strong><span style="display: inline-block; transform: rotate({{{{ lgRot0.{fl} }}}})">⌄</span></button>
<sc-if value="{{{{ lgF.{fl} }}}}" hint-placeholder-val="{{{{ true }}}}"><div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 16px 24px; font-size: 13px">''' + ''.join(f'<div style="display: flex; flex-direction: column; gap: 4px"><span style="color: #5B5B5B; font-size: 12px">{k}</span><strong style="font-weight: 600">{v}</strong></div>' for k, v in [('สถาบัน', 'Locarb Banking'), ('ช่วงเวลารายงาน', '2025-01-01 – 2025-12-31'), ('วิธีการ', 'PCAF Standard 2022 (basic)'), ('การปล่อยจากการลงทุนรวม', '5,086.95 tCO₂e'), ('ยอดคงค้าง', '16.6B บาท'), ('ความครอบคลุม', '100%'), ('คะแนนคุณภาพข้อมูลถ่วงน้ำหนัก (DQS)', '2.03 / 5'), ('วันที่สร้าง', '04 ธ.ค. 2026')]) + '</div></sc-if>', 'gap: 18px; padding: 16px 22px')
    secs = ''
    for i, (n, content) in enumerate(FE_SECTIONS, start=2):
        fl = FLAG('frs_' + str(i), False)
        secs += card(f'<button class="lgsech" onClick="{{{{ lgT.{fl} }}}}"><span style="color: {TEAL}">ส่วนที่ {i}</span><span style="color: #C4C4C4">|</span><strong style="flex: 1; font-weight: 500; text-align: left">{n}</strong><span style="display: inline-block; transform: rotate({{{{ lgRot.{fl} }}}})">›</span></button><sc-if value="{{{{ lgF.{fl} }}}}" hint-placeholder-val="{{{{ false }}}}">{content}</sc-if>', 'gap: 14px; padding: 16px 22px')
    return page('fe_2', fe_band(2) + '\n' + body(fe_subtabs(0, 'สร้างรายงาน', 'ประวัติ', 'fe_2', 'fe_2b'), f, cover, secs, gap=12, pad='18px 40px 40px'), grey=True)

def fe_history():
    dl = f'<span style="display: inline-flex; gap: 6px"><button class="lgib lgtip" data-tip="ดาวน์โหลด Excel" onClick="{TOAST("frh_x", "กำลังดาวน์โหลด PCAF_2025.xlsx")}">{act_btn(FE, "M12 11v6M9 14l3 3 3-3")}</button><button class="lgib lgtip" data-tip="ดาวน์โหลด PDF" onClick="{TOAST("frh_p", "กำลังดาวน์โหลด PCAF_2025.pdf")}">{act_btn("#D9453B", "M12 11v6M9 14l3 3 3-3")}</button></span>'
    t = table(['สร้างเมื่อ', 'ปีที่รายงาน', 'รูปแบบ', 'สร้างโดย', 'สถานะ', 'ดาวน์โหลด'], [('19 ต.ค. 2026', '2025', 'Excel + PDF', 'System Admin', status_chip('พร้อม'), dl)], ['left'] * 5 + ['center'])
    return page('fe_2b', fe_band(2, True) + '\n' + body(fe_subtabs(1, 'สร้างรายงาน', 'ประวัติ', 'fe_2', 'fe_2b'), card(t + pager(10, '1–1 จาก 1'), 'padding: 18px; gap: 10px'), pad='18px 40px 40px'), grey=True)

def fe_modals():
    addb = grid2(field('เลขประจำตัวผู้เสียภาษี', inp('0-1055-59999-99-9') + '<span style="font-size: 11px; color: #818181">เลขผู้เสียภาษี 13 หลัก ใช้จับคู่ผู้ใช้ SSO เมื่อเข้าสู่ระบบ</span>', True, True), field('ชื่อ (ภาษาอังกฤษ)', inp('ชื่อบริษัท'), True), field('ชื่อ (ภาษาไทย) (ไม่บังคับ)', inp('ชื่อบริษัท')), field('ภาคธุรกิจ - ISIC (หลัก)', dsel('ab_isic', ['A - เกษตรกรรม ป่าไม้ และประมง', 'B - เหมืองแร่และเหมืองหิน', 'C - การผลิต', 'D - ไฟฟ้า ก๊าซ ไอน้ำ'], ' '), True, True), field('ภาคธุรกิจ - TSIC (ไม่บังคับ)', dsel('ab_tsic', ['01 การเพาะปลูกพืช', '10 การผลิตผลิตภัณฑ์อาหาร'], '- เลือกภาคธุรกิจ (ไม่บังคับ) -'), False, True), field('สถานะการจดทะเบียน', f'<span style="display: flex; gap: 18px; font-size: 14px; font-weight: 400"><label><input type="radio" name="ls"> จดทะเบียน</label><label><input type="radio" name="ls"> ไม่จดทะเบียน</label><label><input type="radio" name="ls" checked> ไม่ระบุ</label></span><span style="font-size: 11px; color: #818181">ผู้กู้จะถูกถามเมื่อเข้าสู่ระบบ</span>', False, True))
    addl = grid2(field('เลขอ้างอิงสินเชื่อ', inp('เช่น LN-0001-2026'), True), field('ผู้กู้', dsel('al_b', ['Chiangmai Ceramics Co.', 'Bangkok Foods Co.', 'Udon Agro Co.'], 'เลือกผู้กู้'), True), field('ประเภทสินทรัพย์', dsel('al_ac', ['สินเชื่อธุรกิจ', 'หุ้นและหุ้นกู้จดทะเบียน', 'สินเชื่อโครงการ'], 'เลือกประเภท'), True), field('วันที่เริ่มสินเชื่อ', inp('DD/MM/YYYY'), True), field('เงินต้น (บาท)', inp('0'), True), field('ยอดคงค้าง (บาท)', inp('0'), True))
    editb = grid2(field('ชื่อ (ภาษาอังกฤษ)', inp(val='Udon Agro Co.'), True), field('ชื่อ (ภาษาไทย)', inp(val='อุดร อะโกร')), field('ภาคธุรกิจ - ISIC', inp(val='A011310 · การปลูกผักและแตง พืชราก และหัว'), True, True))
    return (modal('fe_addb', '+ เพิ่มผู้กู้', addb, 560, btn2('ยกเลิก', '{{ lgClose }}') + btn('สร้างผู้กู้', icon='', click=TOAST('ab_ok', 'สร้างผู้กู้แล้ว (ต้นแบบ: ไม่ได้บันทึกจริง)')))
            + modal('fe_addloan', '+ เพิ่มสินเชื่อ', addl, 640, btn2('ยกเลิก', '{{ lgClose }}') + btn('เพิ่มสินเชื่อ', icon='', click=TOAST('al_ok', 'เพิ่มสินเชื่อแล้ว (ต้นแบบ: ไม่ได้บันทึกจริง)')))
            + modal('fe_editb', 'แก้ไขผู้กู้', editb, 560, btn2('ยกเลิก', '{{ lgClose }}') + btn('บันทึก', icon='', click=TOAST('eb_ok', 'บันทึกการแก้ไขแล้ว (ต้นแบบ: ไม่ได้บันทึกจริง)'))))

# ---------------------------------------------------------------- settings
def st_templates():
    tools = f'<div style="display: flex; gap: 12px; align-items: center">{SEARCH}<span style="flex: 1"></span>{btn("สร้างกิจกรรมรายเดือน", color=FE, click=OPEN("st_gen"))}{btn("เพิ่มรูปแบบกิจกรรม", click=OPEN("tpl_add1"))}</div>'
    gen = lambda d: f'<span style="display: inline-flex; flex-direction: column; align-items: center; gap: 2px">{status_chip("สร้างแล้ว")}<span style="font-size: 11px; color: #9E9E9E">{d}</span></span>'
    tg = lambda k: f'<button class="lgib" onClick="{{{{ lgT.{FLAG(k, True)} }}}}" aria-label="เปิดปิดรายเดือน"><span style="display: {{{{ lgDisp.{k} }}}}">{toggle(True)}</span><span style="display: {{{{ lgDispN.{k} }}}}">{toggle(False)}</span></button>'
    rows = [('AT-2', tg('tpl_2'), '2026', 'Locarb Banking HQ', 'Locarb Banking Site', 'มิเตอร์ไฟฟ้า ชั้น 1', 'พลังงาน', '(Resell) Electricity; grid mix (MEA / PEA)', 'kWh', gen('23/11/2026'), '—'), ('AT-1', tg('tpl_1'), '2026', 'Locarb Banking HQ', 'Locarb Banking Site', 'มิเตอร์น้ำ ชั้น 1', 'น้ำ', 'Provincial Waterworks Authority (PWA)', 'm³', gen('19/10/2026'), '—')]
    return page('st_0', body(tools, table(['ID', 'รายเดือน', 'ปี', 'องค์กรย่อย', 'ไซต์', 'สินทรัพย์', 'กลุ่มการปล่อย', 'แหล่งที่มา', 'หน่วย', 'สถานะกิจกรรม', 'หมายเหตุ'], rows, ['left'] * 9 + ['center', 'left']), pager(50, '1–2 จาก 2'), pad='28px 40px 40px'))
def st_econ():
    fl = FLAG('ei_new', False)
    tools = f'<div style="display: flex; gap: 12px; align-items: center">{SEARCH}<span style="flex: 1"></span>{btn("เพิ่มตัวชี้วัดทางเศรษฐกิจ", click="{{ lgT." + fl + " }}")}</div>'
    newrow = f'<sc-if value="{{{{ lgF.{fl} }}}}" hint-placeholder-val="{{{{ false }}}}"><tr style="background: #F7FBFA"><td>CI-2</td><td>{inp("ภาษาอังกฤษเท่านั้น")}</td><td>{inp("ภาษาไทยเท่านั้น")}</td><td>{inp("หน่วย")}</td><td style="text-align: center"><span class="cbk" style="border-color: #BDBDBD; color: transparent">✓</span></td><td style="text-align: center; white-space: nowrap"><button class="lgbtn2" onClick="{{{{ lgT.{fl} }}}}">ยกเลิก</button> <button class="lgbtn" style="height: 34px" onClick="{TOAST("ei_save", "เพิ่มตัวชี้วัดแล้ว (ต้นแบบ: ไม่ได้บันทึกจริง)")}">บันทึก</button></td></tr></sc-if>'
    rows = f'<tr><td>EI-1</td><td>Eco-Eff 2026</td><td>ประสิทธิภาพเชิงนิเวศเศรษฐกิจ 2026</td><td>ล้านบาท</td><td style="text-align: center"><span class="cbk">✓</span></td><td style="text-align: center"><button class="lgib" onClick="{{{{ lgT.{FLAG("ei1_on", True)} }}}}"><span style="display: {{{{ lgDisp.ei1_on }}}}">{toggle(True)}</span><span style="display: {{{{ lgDispN.ei1_on }}}}">{toggle(False)}</span></button></td></tr>'
    t = f'<div class="lgtw"><table class="lgtb"><thead><tr><th>ID</th><th>ชื่อตัวชี้วัด (อังกฤษ)</th><th>ชื่อตัวชี้วัด (ไทย)</th><th>หน่วย</th><th style="text-align: center">ปีฐาน</th><th style="text-align: center">เปิดใช้งาน</th></tr></thead><tbody>{newrow}{rows}</tbody></table></div>'
    return page('st_1', body(tools, t, pager(50, '1–1 จาก 1'), pad='28px 40px 40px'))
FILES = [('ใบแจ้งค่าไฟฟ้า_ต.ค.2026.pdf', 'PDF', '184.20 KB', '25 พ.ย. 2026', '25 พ.ย. 2026'), ('ใบเสร็จน้ำมัน_กข9886_ต.ค.png', 'IMAGE', '9.67 KB', '25 พ.ย. 2026', '23 พ.ย. 2026'), ('ใบเสร็จน้ำมัน_กก2221_ต.ค.png', 'IMAGE', '9.67 KB', '23 พ.ย. 2026', '23 พ.ย. 2026'), ('ใบแจ้งค่าน้ำ_ก.ย.2026.pdf', 'PDF', '96.04 KB', '19 ต.ค. 2026', '19 ต.ค. 2026'), ('template_39_activities.xlsx', 'EXCEL', '22.31 KB', '19 ต.ค. 2026', '19 ต.ค. 2026')]
def st_files():
    tools = f'<div style="display: flex; flex-wrap: wrap; gap: 14px; align-items: center">{fld("องค์กรย่อย", chips("Locarb Banking HQ", "สาขาโล-คาร์บ", more="+1"), "380px")}{fld("ปี", CAL + selx("sf_y", [("2026", "2026"), ("2025", "2025")]), "200px")}{fld("ประเภท", selx("sf_t", [("all", "ไฟล์ทั้งหมด"), ("pdf", "PDF"), ("img", "รูปภาพ"), ("xls", "Excel")]), "200px")}{SEARCH}</div>'
    rows = []
    for i, (n, t, s, u, d) in enumerate(FILES):
        m = menu('file_menu_' + str(i), [('ดูตัวอย่าง', OPEN('file_prev'), False), ('ดาวน์โหลด', TOAST('fdl_' + str(i), 'กำลังดาวน์โหลด ' + n), False), ('ลบ', OPEN('file_del'), True)])
        rows.append((f'<button class="lglink" onClick="{OPEN("file_prev")}" style="text-decoration: underline; color: {NAVY}; font-weight: 400; padding: 0">{n}</button>', t, s, 'Locarb Banking HQ', u, d, f'<span class="lgpopw"><button class="lgib" onClick="{OPEN("file_menu_" + str(i))}" aria-label="ตัวเลือกเพิ่มเติม">⋯</button>{m}</span>'))
    return page('st_2', body(tools, table(['ชื่อไฟล์', 'ประเภท', 'ขนาด', 'องค์กรย่อย', 'อัปเดตล่าสุด', 'วันที่อัปโหลด', ''], rows, ['left', 'left', 'right', 'left', 'left', 'left', 'center'], cb=True), pager(50, '1–5 จาก 5'), pad='28px 40px 40px'))
def st_access():
    tools = f'<div style="display: flex; flex-wrap: wrap; gap: 12px; align-items: center"><div class="lgf" style="flex: 0 1 380px; height: 40px">{selx("sa_org", [("all", "ทุกองค์กร")] + [(o, o) for o in SUBS])}</div><div class="lgf" style="flex: 0 0 140px; height: 40px">{selx("sa_role", [("all", "ทุกบทบาท"), ("admin", "ผู้ดูแลระบบ"), ("user", "ผู้ใช้")])}</div><div class="lgf" style="flex: 0 0 140px; height: 40px">{selx("sa_st", [("all", "ทุกสถานะ"), ("a", "เปิดใช้งาน"), ("p", "รอยืนยัน")])}</div><span style="flex: 1"></span>{btn("เชิญสมาชิกใหม่", click=OPEN("st_invite"))}</div>'
    act = status_chip('เปิดใช้งาน')
    trash = lambda dis=False: f'<button class="lgib" {"disabled" if dis else ""} onClick="{OPEN("mem_del")}" aria-label="ลบสมาชิก" style="opacity: {0.3 if dis else 1}">🗑</button>'
    adm = table(['ชื่อที่แสดง', 'อีเมล', 'บทบาท', 'สถานะ', ''], [(av('SA') + 'System Admin (คุณ)', 'admin@locarb.green', 'ผู้ดูแลระบบ', act, trash(True)), (av('LB') + 'Locarb Banking Admin', 'admin.banking@locarb.green', 'ผู้ดูแลระบบ', act, trash()), (av('Na') + 'Natthayakorn', 'natthayakorn@locarb.green', 'ผู้ดูแลระบบ', act, trash())], ['left'] * 4 + ['center'])
    usr = table(['ชื่อที่แสดง', 'อีเมล', 'บทบาท', 'สถานะ', ''], [(av('วส') + 'วิภา ส.', 'wipa.s@locarb.green', 'ผู้บันทึกข้อมูล', act, trash()), (av('ธก') + 'ธนา ก.', 'thana.k@locarb.green', 'ผู้ตรวจสอบ', act, trash()), (av('สร') + 'สุภาพร ร.', 'supaporn.r@locarb.green', 'ผู้บันทึกข้อมูล (สาขาโล-คาร์บ)', act, trash())], ['left'] * 4 + ['center'])
    h = lambda t: f'<div style="border-left: 3px solid {NAVY}; padding-left: 8px; font-size: 17px; font-weight: 600">{t}</div>'
    tabs = f'          <div class="lgband"><div class="lgtabs"><button aria-current="page" style="background: {TEAL}; color: #FFFFFF">สมาชิก</button><button disabled title="ยังไม่เปิดใช้งาน" style="background: #E0E0E0; color: #9E9E9E; cursor: not-allowed">บทบาทและสิทธิ์</button></div></div>'
    return page('st_3', tabs + '\n' + body(tools, h('ผู้ดูแลระบบ'), adm, pager(10, '1–3 จาก 3'), h('ผู้ใช้'), usr, pager(10, '1–3 จาก 3'), pad='20px 40px 40px'))
def biz_tree():
    B = lambda d: f'<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="{d}"></path></svg>'
    org = 'M3 21h18M5 21V7l7-4v18M19 21V11l-7-3'; site = 'M12 21s-7-6-7-11a7 7 0 0 1 14 0c0 5-7 11-7 11zM12 12a2 2 0 1 0 0-4 2 2 0 0 0 0 4z'
    tree = [(0, org, 'Locarb Banking'), (1, org, 'Locarb Banking HQ'), (2, site, 'Locarb Banking Site'), (1, org, 'สาขาโล-คาร์บ'), (2, site, 'อาคาร 1'), (2, site, 'อาคารหลัก'), (1, org, 'สาขาอุตรดิตถ์'), (2, site, 'อาคารหลัก ')]
    META['sels']['bs_node'] = 'n0'
    t = ''.join(f'<button class="lgnode" onClick="{{{{ lgSet.bs_node__n{i} }}}}" style="margin-left: {lv * 18}px; background: {{{{ lgOnBg.bs_node__n{i} }}}}; color: {{{{ lgOnFg.bs_node__n{i} }}}}">{B(d)}<span style="flex: 1; text-align: left">{n}</span></button>' for i, (lv, d, n) in enumerate(tree))
    return f'<div style="flex: 0 0 260px; border: 1px solid #E0E0E0; border-radius: 6px; padding: 12px; display: flex; flex-direction: column; gap: 2px; min-height: 560px">{t}</div>'
def st_biz():
    inpx = lambda l, v, dis=False: f'<label style="display: flex; flex-direction: column; gap: 8px; font-size: 14px; font-weight: 600">{l}<input class="lgin" value="{v}"{" disabled" if dis else ""}></label>'
    tabs = f'<div class="lgtabs" style="border: 1px solid #E0E0E0"><button style="background: {TEAL}; color: #FFFFFF">โปรไฟล์</button><button onClick="{{{{ lgNav.st_4b }}}}" style="background: #FFFFFF; color: {NAVY}">สินทรัพย์</button></div>'
    form = f'''<div style="display: flex; flex-direction: column; gap: 20px; padding: 18px 22px; flex: 1">
  {tabs}
  <div style="display: flex; align-items: center; gap: 16px"><span style="position: relative; width: 90px; height: 90px; border-radius: 999px; background: #C9C9C9; color: #FFFFFF; font-size: 32px; display: flex; align-items: center; justify-content: center">LB<button class="lgib" onClick="{TOAST('logo_up', 'เลือกไฟล์โลโก้ (ต้นแบบ)')}" style="position: absolute; right: -2px; bottom: -2px; width: 28px; height: 28px; border-radius: 999px; background: {TEAL}; color: #FFFFFF">✎</button></span><div><strong style="font-weight: 600">โลโก้องค์กร</strong><div style="font-size: 12px; color: #5B5B5B">โลโก้จะแสดงในโปรไฟล์และรายงานของคุณ</div></div></div>
  <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(min(300px, 100%), 1fr)); gap: 18px 28px; max-width: 760px">{inpx("ชื่อองค์กรที่แสดง *", "Locarb Banking")}{inpx("รหัสองค์กร", "39", True)}{inpx("ชื่อองค์กร (ภาษาอังกฤษ) *", "Locarb Banking")}{inpx("ชื่อองค์กร (ภาษาไทย) *", "Locarb Banking")}<label style="display: flex; flex-direction: column; gap: 8px; font-size: 14px; font-weight: 600">ประเภทอุตสาหกรรม (ไม่บังคับ){dsel("bs_ind", ["การเงินและการธนาคาร", "การผลิต", "พลังงาน", "เกษตรกรรม"])}</label></div>
  <span style="flex: 1"></span><button class="lgbtn" style="justify-content: center" onClick="{TOAST('bs_save', 'บันทึกโปรไฟล์องค์กรแล้ว (ต้นแบบ: ไม่ได้บันทึกจริง)')}">บันทึก</button>
</div>'''
    return page('st_4', body(f'<div style="display: flex; flex-wrap: wrap; gap: 18px; align-items: stretch">{biz_tree()}<div style="flex: 1 1 520px; border: 1px solid #E0E0E0; border-radius: 6px; display: flex">{form}</div></div>', pad='24px 40px 40px'))
def st_biz_asset():
    tabs = f'<div class="lgtabs" style="border: 1px solid #E0E0E0"><button onClick="{{{{ lgNav.st_4 }}}}" style="background: #FFFFFF; color: {NAVY}">โปรไฟล์</button><button style="background: {TEAL}; color: #FFFFFF">สินทรัพย์</button></div>'
    rows = [(n, t, g, 'Locarb Banking HQ', 'Locarb Banking Site', status_chip('เป็นเจ้าของและใช้งาน'), f'<button class="lgib" onClick="{OPEN("asset_del")}" aria-label="ลบ" style="color: #D9453B">🗑</button>') for n, t, g in [('กข 8888', 'ยานพาหนะ', 'เชื้อเพลิง'), ('รถยนต์ กก 2221', 'ยานพาหนะ', 'เชื้อเพลิง'), ('มิเตอร์น้ำ ชั้น 1', 'เครื่องจักร/อุปกรณ์', 'น้ำ'), ('มิเตอร์ไฟฟ้า ชั้น 1', 'เครื่องจักร/อุปกรณ์', 'พลังงาน'), ('รถยนต์ กข 9886', 'ยานพาหนะ', 'เชื้อเพลิง')]]
    inner = f'<div style="display: flex; flex-direction: column; gap: 16px; padding: 18px 22px; flex: 1; min-width: 0">{tabs}<div style="display: flex; gap: 12px; align-items: center">{SEARCH}<span style="flex: 1"></span>{btn("สินทรัพย์ใหม่", click=OPEN("asset_add"))}</div>{table(["ชื่อสินทรัพย์", "ประเภทสินทรัพย์", "กลุ่มการปล่อย", "องค์กรย่อย", "ไซต์", "สถานะสินทรัพย์", ""], rows, ["left"] * 5 + ["center", "center"])}{pager(100, "1–5 จาก 5")}</div>'
    return page('st_4b', body(f'<div style="display: flex; flex-wrap: wrap; gap: 18px; align-items: stretch">{biz_tree()}<div style="flex: 1 1 520px; border: 1px solid #E0E0E0; border-radius: 6px; display: flex; min-width: 0">{inner}</div></div>', pad='24px 40px 40px'))
def st_api():
    tools = f'<div style="display: flex; gap: 12px; align-items: center">{SEARCH}<span style="flex: 1"></span>{btn("สร้าง API Key", click=OPEN("api_new"))}</div>'
    rows = [('ERP Integration', 'ส่งข้อมูลค่าไฟรายเดือนจากระบบบัญชี', '12/09/2026', 'System Admin', status_chip('ใช้งาน'), '20/11/2026', 'System Admin', '03/12/2026 · 08:15')]
    return page('st_5', body(tools, table(['ชื่อบริการ', 'คำอธิบาย', 'วันที่สร้าง', 'สร้างโดย', 'สถานะ', 'อัปเดตล่าสุด', 'อัปเดตโดย', 'ใช้งานล่าสุด'], rows), pager(100, '1–1 จาก 1'), pad='28px 40px 40px'))

def settings_modals():
    inv = grid2(field('อีเมล', inp('name@company.com'), True, True), field('บทบาท', dsel('inv_role', ['ผู้ดูแลระบบ', 'ผู้บันทึกข้อมูล', 'ผู้ตรวจสอบ', 'ผู้ดูข้อมูล'], 'เลือกบทบาท'), True, True), field('องค์กรย่อย', dsel('inv_sub', SUBS, 'เลือกองค์กรย่อย'), True, True))
    api = grid2(field('ชื่อบริการ', inp('ชื่อบริการ'), True, True), field('คำอธิบาย', '<textarea class="lgin" rows="3" style="height: auto; padding: 10px"></textarea>', False, True)) + f'<label class="lglg" style="align-items: flex-start; margin-top: 14px; font-size: 13px; line-height: 1.6"><input type="checkbox" checked="{{{{ lgF.{FLAG("api_ack", False)} }}}}" onChange="{{{{ lgT.api_ack }}}}"><span class="cbk2" style="margin-top: 3px"></span>ข้าพเจ้ารับทราบว่า API Key นี้อนุญาตให้บริการภายนอกเข้าถึงข้อมูลของข้าพเจ้าภายในขอบเขตสิทธิ์ที่กำหนด และยอมรับความรับผิดชอบในการเก็บรักษาคีย์อย่างปลอดภัย</label>'
    asset = grid2(field('ชื่อสินทรัพย์', inp('ชื่อสินทรัพย์'), True, True), field('ประเภทสินทรัพย์', dsel('as_t', ['ยานพาหนะ', 'เครื่องจักร/อุปกรณ์', 'อาคาร'], 'เลือกประเภท'), True), field('กลุ่มการปล่อย', dsel('as_g', ['พลังงาน', 'เชื้อเพลิง', 'น้ำ', 'ของเสีย'], 'เลือกกลุ่ม'), True), field('ไซต์', dsel('as_s', ['Locarb Banking Site', 'อาคาร 1', 'อาคารหลัก'], 'เลือกไซต์'), True), field('สถานะสินทรัพย์', dsel('as_st', ['เป็นเจ้าของและใช้งาน', 'เช่าใช้งาน', 'ให้เช่า']), True))
    prev = '<div style="display: flex; flex-direction: column; align-items: center; gap: 12px"><div style="width: 100%; height: 340px; background: #F2F2F2; border-radius: 6px; display: flex; align-items: center; justify-content: center; color: #818181">ตัวอย่างไฟล์ (ต้นแบบ)</div><span style="font-size: 13px; color: #5B5B5B">ใบแจ้งค่าไฟฟ้า_ต.ค.2026.pdf · 184.20 KB · Locarb Banking HQ</span></div>'
    conf = lambda key, title, text, tid, msg: modal(key, title, f'<p style="margin: 0; line-height: 1.7">{text}</p>', 460, btn2('ยกเลิก', '{{ lgClose }}') + btn('ลบ', icon='', color='#D9453B', click=TOAST(tid, msg)))
    return (modal('st_invite', 'เชิญสมาชิกใหม่', inv, 520, btn('เชิญ', icon='', click=TOAST('inv_ok', 'ส่งคำเชิญแล้ว (ต้นแบบ: ไม่ได้ส่งอีเมลจริง)')))
            + modal('api_new', 'สร้าง API Key', api, 560, btn('สร้าง API Key', icon='', click=TOAST('api_ok', 'สร้าง API Key แล้ว (ต้นแบบ: ไม่ได้สร้างคีย์จริง)')))
            + modal('asset_add', 'สินทรัพย์ใหม่', asset, 600, btn2('ยกเลิก', '{{ lgClose }}') + btn('บันทึก', icon='', click=TOAST('as_ok', 'เพิ่มสินทรัพย์แล้ว (ต้นแบบ: ไม่ได้บันทึกจริง)')))
            + modal('st_gen', 'สร้างกิจกรรมรายเดือน', '<p style="margin: 0; line-height: 1.7">ระบบจะสร้างรายการข้อมูลกิจกรรมรายเดือนตามรูปแบบกิจกรรมที่เปิด "รายเดือน" ไว้ (2 รูปแบบ) สำหรับเดือนที่ยังไม่มีข้อมูล ต้องการดำเนินการต่อหรือไม่?</p>', 520, btn2('ยกเลิก', '{{ lgClose }}') + btn('สร้าง', icon='', color=FE, click=TOAST('gen_ok', 'สร้างกิจกรรมรายเดือนแล้ว 2 รายการ (ต้นแบบ: ไม่ได้บันทึกจริง)')))
            + modal('file_prev', 'ดูตัวอย่างไฟล์', prev, 720, btn2('ปิด', '{{ lgClose }}') + btn('ดาวน์โหลด', icon='', click=TOAST('fp_dl', 'กำลังดาวน์โหลดไฟล์')))
            + conf('file_del', 'ลบไฟล์', 'ต้องการลบไฟล์นี้ใช่หรือไม่? ข้อมูลกิจกรรมที่อ้างอิงไฟล์นี้จะไม่มีไฟล์หลักฐานแนบ', 'fd_ok', 'ลบไฟล์แล้ว (ต้นแบบ: ไม่ได้ลบจริง)')
            + conf('mem_del', 'ลบสมาชิก', 'ต้องการนำสมาชิกคนนี้ออกจากองค์กรใช่หรือไม่?', 'md_ok', 'นำสมาชิกออกแล้ว (ต้นแบบ: ไม่ได้ลบจริง)')
            + conf('asset_del', 'ลบสินทรัพย์', 'ต้องการลบสินทรัพย์นี้ใช่หรือไม่? สินทรัพย์ที่มีข้อมูลกิจกรรมแล้วจะลบไม่ได้', 'ad_ok', 'ลบสินทรัพย์แล้ว (ต้นแบบ: ไม่ได้ลบจริง)')
            + conf('eco_del', 'ลบข้อมูล', 'ต้องการลบข้อมูลประสิทธิภาพเชิงนิเวศรายการนี้ใช่หรือไม่?', 'ed_ok', 'ลบข้อมูลแล้ว (ต้นแบบ: ไม่ได้ลบจริง)'))

# ---------------------------------------------------------------- account + header modals + see more
def account():
    META['sels']['acc_tab'] = 'p'
    side = f'<div style="flex: 0 0 240px; display: flex; flex-direction: column; border: 1px solid #E0E0E0; border-radius: 6px; overflow: hidden; align-self: flex-start"><button class="lgacc" onClick="{{{{ lgSet.acc_tab__p }}}}" style="background: {{{{ lgOnBg.acc_tab__p }}}}; color: {{{{ lgOnFg.acc_tab__p }}}}">โปรไฟล์ผู้ใช้</button><button class="lgacc" onClick="{{{{ lgSet.acc_tab__pw }}}}" style="background: {{{{ lgOnBg.acc_tab__pw }}}}; color: {{{{ lgOnFg.acc_tab__pw }}}}">รหัสผ่าน</button></div>'
    inpx = lambda l, v='', ph='', dis=False, t='text': f'<label style="display: flex; flex-direction: column; gap: 8px; font-size: 14px; font-weight: 600">{l}<input class="lgin" type="{t}" value="{v}" placeholder="{ph}"{" disabled" if dis else ""}></label>'
    prof = f'''<div style="display: flex; flex-direction: column; gap: 20px; padding: 22px">
  <div style="display: flex; align-items: center; gap: 16px"><span style="position: relative; width: 80px; height: 80px; border-radius: 999px; background: #C9C9C9; color: #FFFFFF; font-size: 28px; display: flex; align-items: center; justify-content: center">SA<span style="position: absolute; right: -2px; bottom: -2px; width: 26px; height: 26px; border-radius: 999px; background: {TEAL}; color: #FFFFFF; font-size: 13px; display: flex; align-items: center; justify-content: center">✎</span></span><div><strong style="font-weight: 600">รูปโปรไฟล์</strong><div style="font-size: 12px; color: #5B5B5B">รูปนี้จะแสดงในโปรไฟล์ของคุณ</div></div></div>
  <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(min(300px, 100%), 1fr)); gap: 18px 28px">{inpx("ชื่อที่แสดง *", "System Admin")}{inpx("ชื่อ (ไม่บังคับ)", ph="ชื่อ")}{inpx("ตำแหน่งงาน (ไม่บังคับ)", ph="ตำแหน่งงาน")}<span></span>{inpx("อีเมล *", "admin@locarb.green", dis=True)}{inpx("โทรศัพท์ (ไม่บังคับ)", ph="โทรศัพท์")}</div>
  <button class="lgbtn" style="justify-content: center" onClick="{TOAST('acc_save', 'บันทึกโปรไฟล์แล้ว (ต้นแบบ: ไม่ได้บันทึกจริง)')}">บันทึก</button>
</div>'''
    pw = f'''<div style="display: flex; flex-direction: column; gap: 18px; padding: 22px; max-width: 520px">{inpx("รหัสผ่านปัจจุบัน *", ph="รหัสผ่านปัจจุบัน", t="password")}{inpx("รหัสผ่านใหม่ *", ph="รหัสผ่านใหม่", t="password")}{inpx("ยืนยันรหัสผ่านใหม่ *", ph="ยืนยันรหัสผ่านใหม่", t="password")}<span style="font-size: 12px; color: #5B5B5B">อย่างน้อย 8 ตัวอักษร มีตัวพิมพ์ใหญ่ ตัวพิมพ์เล็ก ตัวเลข และอักขระพิเศษ</span><button class="lgbtn" style="justify-content: center" onClick="{TOAST('pw_save', 'ต้นแบบนี้ไม่เปลี่ยนรหัสผ่านจริง')}">เปลี่ยนรหัสผ่าน</button></div>'''
    return page('acct', body(f'<div style="display: flex; flex-wrap: wrap; gap: 18px; align-items: flex-start">{side}<div style="flex: 1 1 520px; border: 1px solid #E0E0E0; border-radius: 6px">{ifv("acc_tab", "p", prof)}{ifv("acc_tab", "pw", pw)}</div></div>', pad='28px 40px 40px'))

def header_modals():
    orgs = [('Lo', 'LoCarb'), ('LB', 'Locarb Banking'), ('SS', 'Siam Steelworks PCL'), ('BF', 'Bangkok Foods Co.')]
    ol = ''.join(f'<button class="lgorg" onClick="{TOAST("org_" + a, "ต้นแบบนี้แสดงเฉพาะองค์กร Locarb Banking") if n != "Locarb Banking" else "{{ lgClose }}"}"><span style="width: 52px; height: 52px; border-radius: 999px; background: #3F8F82; color: #FFFFFF; display: flex; align-items: center; justify-content: center; font-size: 18px">{a}</span><span style="flex: 1; text-align: left; font-size: 16px">{n}</span>{"<span style=\"color: " + TEAL + "\">✓</span>" if n == "Locarb Banking" else ""}</button>' for a, n in orgs)
    sw = modal('switch_org', 'กรุณาเลือกองค์กร', f'<div class="lgsbox" style="width: 100%; justify-content: flex-start; padding: 0 12px; margin-bottom: 12px"><input placeholder="ค้นหา..." style="border: 0; outline: 0; font: inherit; flex: 1"></div><div style="display: flex; flex-direction: column; gap: 6px">{ol}</div>', 460)
    see = lambda key, title, items, mx, ticks: modal(key, title, hbars(items, mx, ticks, label_w=180, h=26), 900)
    parts = [('ขอบเขตที่ 1', S1, 12.15), ('ขอบเขตที่ 2', S2, 0.95), ('ขอบเขตที่ 3', S3, 2.78), ('นอกขอบเขต', OUT, 0.97)]
    bizm = modal('see_biz', 'การปล่อยตามโครงสร้างธุรกิจ', ''.join(f'<div style="display: flex; align-items: center; gap: 10px; margin-bottom: 12px"><span style="flex: 0 0 170px; font-size: 13px; text-align: right">{n}</span><div style="flex: 1; display: flex; height: 34px">{"".join(f"<span class=\"lgtip\" data-tip=\"{pn}: {v * f:.2f} tCO₂e\" style=\"width: {v * f / 17 * 100:.2f}%; background: {c}\"></span>" for pn, c, v in parts)}</div></div>' for n, f in [('Locarb Banking HQ', 1.0), ('สาขาโล-คาร์บ', 0.0), ('สาขาอุตรดิตถ์', 0.0)]) + f'<div class="lgticks" style="margin-left: 180px">{"".join(f"<span>{i}</span>" for i in range(0, 18))}</div>', 900)
    return sw + see('see_assets', 'การปล่อยตามสินทรัพย์', ASSETS, 9, list(range(10))) + see('see_sources', 'การปล่อยตามแหล่งที่มา', SOURCES, 14, [0, 2, 4, 6, 8, 10, 12, 14]) + bizm

def tpl_modals():
    return em_add_modals('tpl', 'เพิ่มรูปแบบกิจกรรม')

PAGES = [ov_total(),
         ov_scope(1, 'ov_1', 'ขอบเขตที่ 1', S1, IC1, '76.53', '12.15', [('การเผาไหม้แบบเคลื่อนที่ (บนถนน)', S1, '100.00 %', '12.15 / 12.15 tCO₂e')], {9: [('การเผาไหม้แบบเคลื่อนที่ (บนถนน)', S1, 12.15)]}, ([('รถยนต์ กข 9886', 7.1), ('รถยนต์ กก 2221', 4.1), ('กข 8888', 0.95)], 8, list(range(0, 9))), ([('Gasohol 95', 11.3), ('Gasohol E20', 0.85)], 12, [0, 2, 4, 6, 8, 10, 12]), (12.5, [0, 2, 4, 6, 8, 10, 12]), [0, 5, 10, 15]),
         ov_scope(2, 'ov_2', 'ขอบเขตที่ 2', S2, IC2, '5.98', '0.95', [('ไฟฟ้า', S2, '100.00 %', '0.95 / 0.95 tCO₂e')], {9: [('ไฟฟ้า', S2, 0.95)]}, ([('มิเตอร์ไฟฟ้า ชั้น 1', 0.95)], 1.0, [0, 0.2, 0.4, 0.6, 0.8, 1.0]), ([('Electricity; grid mix (MEA / PEA)', 0.95)], 1.0, [0, 0.2, 0.4, 0.6, 0.8, 1.0]), (1.0, [0, 0.2, 0.4, 0.6, 0.8, 1.0]), [0, 0.5, 1.0]),
         ov_scope(3, 'ov_3', 'ขอบเขตที่ 3', S3, IC3, '17.49', '2.78', [('กิจกรรมที่เกี่ยวกับเชื้อเพลิงและพลังงาน', S3, '75.81 %', '2.11 / 2.78 tCO₂e'), ('สินค้าและบริการที่ซื้อ', '#F7D08A', '24.19 %', '0.67 / 2.78 tCO₂e')], {0: [('สินค้าและบริการที่ซื้อ', '#F7D08A', 0.42)], 9: [('กิจกรรมที่เกี่ยวกับเชื้อเพลิงและพลังงาน', S3, 2.11), ('สินค้าและบริการที่ซื้อ', '#F7D08A', 0.25)]}, ([('รถยนต์ กข 9886', 1.5), ('รถยนต์ กก 2221', 0.85), ('มิเตอร์น้ำ ชั้น 1', 0.27), ('มิเตอร์ไฟฟ้า ชั้น 1', 0.16)], 1.6, [0, 0.4, 0.8, 1.2, 1.6]), ([('Gasohol 95', 2.11), ('Provincial Waterworks Authority (PWA)', 0.42), ('Electricity; grid mix (MEA / PEA)', 0.25)], 2.4, [0, 0.4, 0.8, 1.2, 1.6, 2.0, 2.4]), (3.0, [0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0]), [0, 1, 2, 3]),
         em_import(), eco_dash(), eco_add(), eco_new(), goal_dash(), goal_list(), goal_new(),
         rep_page('rp_0', 0, [('RET-4', 'ม.ค. 2026 – ธ.ค. 2026', 'รายงาน GHGs 2026 ครั้งที่ 1', 'tgo', '1', 'System Admin', 'System Admin', XLS + ' ' + PDF), ('RET-3', 'ม.ค. 2026 – ธ.ค. 2026', 'Lo-carb HQ Report', 'tgo', '1', 'Natthayakorn', 'Natthayakorn', XLS + ' ' + PDF)], '1–2 จาก 2'),
         rep_page('rp_1', 1, [('RES-1', 'ม.ค. 2026 – พ.ย. 2026', 'รายงาน GHG', 'summary', '1', 'System Admin', 'System Admin', XLS)], '1–1 จาก 1'),
         fe_dash(), fe_borrowers(), fe_loans(), fe_borrower_detail(), fe_report(), fe_history(),
         st_templates(), st_econ(), st_files(), st_access(), st_biz(), st_biz_asset(), st_api(), account()]
MODALS = [upload_modals(), em_add_modals(), report_modals(), fe_modals(), settings_modals(), header_modals(), tpl_modals()]
# header menus (rendered in m1 via placeholders)
HDR = {
  'ORGMENU': menu('orgmenu', [('⇄ &nbsp;เปลี่ยนองค์กร', OPEN('switch_org'), False), ('⎋ &nbsp;ออกจากระบบ', TOAST('logout', 'ต้นแบบนี้ไม่ออกจากระบบจริง'), False)]),
  'LANGMENU': menu('langmenu', [('English', TOAST('lang_en', 'ต้นแบบนี้แสดงภาษาไทยเท่านั้น'), False), ('ไทย ✓', '{{ lgClose }}', False)]),
}
TOAST('manual', 'เปิดคู่มือการใช้งาน CarbonCal (ระบบจริงเปิดในแท็บใหม่)')
toast = '<sc-if value="{{ hasLgToast }}" hint-placeholder-val="{{ false }}"><div class="lgtoast" role="status"><span style="width: 22px; height: 22px; border-radius: 999px; background: #FFFFFF; color: #0B9485; display: inline-flex; align-items: center; justify-content: center; font-weight: 700">✓</span><span style="flex: 1">{{ lgToastMsg }}</span><button class="lgx" style="color: #FFFFFF" onClick="{{ lgToastClose }}" aria-label="ปิด">✕</button></div></sc-if>'
for n, vs in [('fe_sv', ['fe', 'int']), ('bd_tab', ['sum', 'loans', 'fin', 'em']), ('bs_node', ['n' + str(i) for i in range(8)]), ('acc_tab', ['p', 'pw'])]:
    for v in vs: REQ(n, v)
open('legacy.html', 'w').write('\n'.join(PAGES) + '\n' + ''.join(MODALS) + toast)
open('legacy_hdr.json', 'w').write(json.dumps(HDR, ensure_ascii=False))
open('legacy_meta.json', 'w').write(json.dumps(META, ensure_ascii=False))
print('pages', len(META['pages']), 'mods', len(META['mods']), 'toasts', len(META['toasts']), 'sels', len(META['sels']), 'flags', len(META['flags']))
