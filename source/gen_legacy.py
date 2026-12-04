# Generates legacy.html: realistic mock pages of the existing CarbonCal menus
# (data and layout taken from qa.carboncal.green, organisation "Locarb Banking", read-only).
NAVY = '#041F3F'; TEAL = '#0B9485'; S1 = '#3D3BE8'; S2 = '#E5534B'; S3 = '#F4B13E'; OUT = '#7A7A7A'; PUR = '#8E54D8'; FE = '#3F9585'
MONTHS = ['ม.ค.', 'ก.พ.', 'มี.ค.', 'เม.ย.', 'พ.ค.', 'มิ.ย.', 'ก.ค.', 'ส.ค.', 'ก.ย.', 'ต.ค.', 'พ.ย.', 'ธ.ค.']
PLUS = '<svg width="20" height="20" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="10" fill="#FFFFFF"></circle><path d="M12 7.5v9M7.5 12h9" stroke="#041F3F" stroke-width="2" stroke-linecap="round"></path></svg>'
CHEV = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#041F3F" stroke-width="2" stroke-linecap="round" aria-hidden="true" style="margin-left: auto; flex: 0 0 auto"><path d="M6 9l6 6 6-6"></path></svg>'
CAL = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#5B5B5B" stroke-width="1.6" aria-hidden="true" style="flex: 0 0 auto"><rect x="3" y="5" width="18" height="16" rx="2"></rect><path d="M3 10h18M8 3v4M16 3v4"></path></svg>'
SEARCH = '<span class="lgsbox" aria-label="ค้นหา"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#041F3F" stroke-width="1.8" aria-hidden="true"><circle cx="11" cy="11" r="7"></circle><path d="M20 20l-3.5-3.5"></path></svg></span>'
DOTS = '<span style="font-size: 18px; letter-spacing: 1px; color: #041F3F">⋯</span>'
INFO = '<span aria-hidden="true" style="display: inline-block; width: 11px; height: 11px; border-radius: 999px; background: #C4C4C4; margin-left: 4px; vertical-align: middle"></span>'
SORTI = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#041F3F" stroke-width="1.5" stroke-linecap="round" aria-hidden="true"><path d="M5 4v16M12 4v16M19 4v16M3 8h4M10 15h4M17 10h4"></path></svg>'

def nav(key):
    return '{{ lgNav.' + key + ' }}'

def page(key, body, grey=False):
    cls = 'legacy lgpage' + (' lggrey' if grey else '')
    return f'''      <sc-if value="{{{{ lgOn.{key} }}}}" hint-placeholder-val="{{{{ false }}}}">
        <section class="{cls}">
{body}
        </section>
      </sc-if>
'''

def band(items, active, icons=None, grey_inner=False):
    out = []
    for i, (label, key) in enumerate(items):
        on = i == active
        ic = ''
        if icons:
            ic = f'<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="{icons[i]}"></path></svg>'
        style = f'background: {TEAL if on else "#FFFFFF"}; color: {"#FFFFFF" if on else NAVY}'
        click = f' onClick="{nav(key)}"' if key else ''
        out.append(f'<button{click} aria-current="{"page" if on else "false"}" style="{style}; display: flex; align-items: center; justify-content: center; gap: 8px">{ic}{label}</button>')
    radius = 'border-radius: 8px' if icons else ''
    return f'          <div class="lgband"><div class="lgtabs" style="{radius}">' + ''.join(out) + '</div></div>'

def fld(label, inner, w='220px', grow=0):
    return f'<div class="lgf" style="flex: {grow} 1 {w}"><span class="lgl">{label}</span>{inner}</div>'

def chips(*names, more=''):
    c = ''.join(f'<span class="chip">{n} ⊗</span>' for n in names)
    m = f'<span style="font-size: 13px">{more}</span>' if more else ''
    return f'<span style="display: flex; align-items: center; gap: 6px; min-width: 0; overflow: hidden">{c}{m}</span>{CHEV}'

def sel(text):
    return f'<span style="font-size: 15px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis">{text}</span>{CHEV}'

def btn(label, icon=PLUS, color=NAVY):
    return f'<button class="lgbtn" style="background: {color}" title="หน้าเดิมของระบบ · ต้นแบบนี้ไม่บันทึกข้อมูล">{icon}{label}</button>'

def table(headers, rows, aligns=None, widths=None, cb=False, head_extra=''):
    aligns = aligns or ['left'] * len(headers)
    th = ''
    if cb: th += '<th style="width: 36px"><span class="cb"></span></th>'
    for i, h in enumerate(headers):
        w = f' width: {widths[i]};' if widths and widths[i] else ''
        th += f'<th style="text-align: {aligns[i]};{w}">{h}</th>'
    trs = ''
    for r in rows:
        tds = '<td><span class="cb"></span></td>' if cb else ''
        for i, c in enumerate(r):
            tds += f'<td style="text-align: {aligns[i]}">{c}</td>'
        trs += f'<tr>{tds}</tr>'
    return f'<div class="lgtw"><table class="lgtb">{head_extra}<thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div>'

def empty_rows(text='ไม่มีข้อมูล', h=300):
    return f'<div style="display: flex; align-items: center; justify-content: center; height: {h}px; background: #FAFAFA; font-size: 14px; color: {NAVY}">{text}</div>'

def pager(per, rng):
    return f'<div class="lgpager"><span>จำนวนต่อหน้า</span><span style="font-weight: 500">{per} ▾</span><span>{rng}</span><button disabled aria-label="หน้าแรก">|‹</button><button disabled aria-label="หน้าก่อน">‹</button><button disabled aria-label="หน้าถัดไป">›</button><button disabled aria-label="หน้าสุดท้าย">›|</button></div>'

def body(*parts, gap=16, pad='24px 40px 40px'):
    return f'          <div class="lgbody" style="gap: {gap}px; padding: {pad}">' + '\n'.join(parts) + '</div>'

def card(inner, style=''):
    return f'<div class="lgcard" style="{style}">{inner}</div>'

def scope_ic(color, d):
    return f'<span style="width: 32px; height: 32px; border-radius: 999px; background: {color}; display: inline-flex; align-items: center; justify-content: center; flex: 0 0 auto"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="{d}"></path></svg></span>'

IC1 = 'M4 20V9l5 3V9l5 3V5h6v15z'; IC2 = 'M13 3L5 14h6l-1 7 8-11h-6z'; IC3 = 'M3 12l18-7-7 18-2-8z'; ICO = 'M9 12h12M17 8l4 4-4 4M14 4H6a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h8'

def donut(segs, total, unit='tCO₂e', size=230, hole=0.5):
    acc = 0; parts = []
    for col, pct in segs:
        parts.append(f'{col} {acc}% {acc + pct}%'); acc += pct
    if acc < 100: parts.append(f'#EDEDED {acc}% 100%')
    inner = int(size * hole)
    inset = (size - inner) // 2
    return f'''<div role="img" aria-label="แผนภูมิวงกลม รวม {total} {unit}" style="position: relative; width: {size}px; height: {size}px; border-radius: 999px; background: conic-gradient({', '.join(parts)}); flex: 0 0 auto"><div style="position: absolute; inset: {inset}px; border-radius: 999px; background: #FFFFFF; display: flex; flex-direction: column; align-items: center; justify-content: center; text-align: center"><span style="font-size: 13px">รวม</span><strong style="font-size: 18px; font-weight: 600">{total}</strong><span style="font-size: 12px">{unit}</span></div></div>'''

def hbars(items, mx, ticks, color=PUR, unit='tCO₂e', label_w=150, h=26):
    rows = ''
    for name, v in items:
        w = max(0.6, v / mx * 100)
        rows += f'<div style="display: flex; align-items: center; gap: 10px; height: {h + 14}px"><span style="flex: 0 0 {label_w}px; font-size: 12px; text-align: right; white-space: nowrap; overflow: hidden; text-overflow: ellipsis" title="{name}">{name}</span><div style="flex: 1; position: relative; height: {h}px"><span title="{name}: {v} {unit}" style="position: absolute; left: 0; top: 0; bottom: 0; width: {w:.2f}%; background: {color}; border-radius: 0 3px 3px 0"></span></div></div>'
    tk = ''.join(f'<span>{t}</span>' for t in ticks)
    return f'''<div class="lghb" style="--lw: {label_w}px">{rows}<div class="lgticks" style="margin-left: {label_w + 10}px">{tk}</div><div style="text-align: center; font-size: 12px; margin-left: {label_w + 10}px">{unit}</div></div>'''

def stacked_month(data, mx, ticks, legend, h=240):
    cols = ''
    for i, m in enumerate(MONTHS):
        segs = data.get(i, [])
        inner = ''.join(f'<span title="{n}: {v} tCO₂e" style="display: block; height: {v / mx * h:.1f}px; background: {c}"></span>' for (n, c, v) in reversed(segs))
        cols += f'<div style="flex: 1; display: flex; flex-direction: column; align-items: center; gap: 8px; border-right: 1px dashed #E6E6E6"><div style="height: {h}px; width: 100%; display: flex; flex-direction: column; justify-content: flex-end; align-items: center"><div style="width: 16px; display: flex; flex-direction: column">{inner}</div></div><span style="font-size: 12px">{m}</span></div>'
    yt = ''.join(f'<span style="position: absolute; right: 0; bottom: {t / mx * h + 22:.0f}px; transform: translateY(50%); font-size: 11px">{t}</span>' for t in ticks)
    leg = ''.join(f'<span style="display: flex; align-items: center; gap: 8px; font-size: 13px"><span class="cbk">✓</span><span style="width: 14px; height: 14px; background: {c}"></span>{n}</span>' for n, c in legend)
    return f'''<div style="display: flex; justify-content: flex-end; flex-wrap: wrap; gap: 10px 22px">{leg}</div>
<div style="display: flex; gap: 10px; align-items: stretch"><div style="position: relative; width: 44px; flex: 0 0 44px"><span style="position: absolute; top: -18px; right: 0; font-size: 12px">tCO₂e</span>{yt}</div><div style="flex: 1; display: flex; border-left: 1px solid #E6E6E6; padding-top: 6px">{cols}</div></div>'''

def lgselect(text):
    return f'<span style="display: inline-flex; align-items: center; gap: 6px; font-size: 14px; border-bottom: 1px solid #9E9E9E; padding: 4px 2px; min-width: 110px">{text}{CHEV}</span>'

def card_head(title, right=''):
    return f'<div style="display: flex; align-items: center; gap: 10px; flex-wrap: wrap"><span style="font-size: 15px; font-weight: 500; flex: 1 1 auto">{title}{INFO}</span>{right}</div>'

def see_more():
    return f'<div style="text-align: right"><span style="color: {TEAL}; font-weight: 500; font-size: 14px">ดูเพิ่มเติม</span></div>'

# ------------------------------------------------------------------ OVERVIEW
OVT = [('การปล่อย GHGs ทั้งหมด', 'ov_0'), ('ขอบเขตที่ 1', 'ov_1'), ('ขอบเขตที่ 2', 'ov_2'), ('ขอบเขตที่ 3', 'ov_3')]

def ov_filters():
    return f'''          <div class="lgfilters">
            {fld('องค์กรย่อย', chips('Locarb Banking HQ', 'สาขาโล-คาร์บ', more='+1'), '460px', 1)}
            {fld('ปีเริ่มต้น', CAL + '<span style="font-size: 15px">2026</span>', '200px')}
            <span style="font-size: 15px">ถึง</span>
            {fld('ปีสิ้นสุด', CAL + '<span style="font-size: 15px">2026</span>', '200px')}
            <span style="color: {TEAL}; font-weight: 500; padding: 0 14px">ค่าเริ่มต้น</span>
            <span class="lgexp" title="ส่งออก"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="1.6" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2"></rect><path d="M12 9v6M9 12l3 3 3-3M3 9h18"></path></svg></span>
          </div>'''

def ov_tabs(active):
    out = ''.join(f'<button onClick="{nav(k)}" aria-current="{"page" if i == active else "false"}" style="background: {TEAL if i == active else "#FFFFFF"}; color: {"#FFFFFF" if i == active else NAVY}">{l}</button>' for i, (l, k) in enumerate(OVT))
    return f'          <div class="lgtabs lgtabs-ov">{out}</div>'

def kpi(label, big, sub, icon=''):
    return card(f'<div style="display: flex; gap: 10px; align-items: flex-start"><div style="flex: 1; display: flex; flex-direction: column; gap: 4px"><span style="font-size: 15px">{label}{INFO}</span><strong style="font-size: 18px; font-weight: 600">{big}</strong><span style="font-size: 14px">{sub}</span></div>{icon}</div>', 'padding: 22px 24px')

def scope_card(title, color, icd, total, items):
    lst = ''.join(f'<div style="display: flex; align-items: center; gap: 10px; font-size: 13px; padding: 4px 0"><span style="width: 12px; height: 12px; border-radius: 3px; background: {c}; flex: 0 0 auto"></span><span style="flex: 1">{n}</span><span>{p}</span></div>' for n, c, p in items)
    segs = [(c, float(p.rstrip('%'))) for n, c, p in items]
    return card(f'''<div style="display: flex; align-items: center; gap: 8px; flex-wrap: wrap">{scope_ic(color, icd)}<span style="font-size: 14px; flex: 1 1 auto">{title}{INFO}</span><span style="display: flex; align-items: center; gap: 8px">{SORTI}{lgselect('มากไปน้อย')}</span></div>
<div style="display: flex; justify-content: center; padding: 10px 0">{donut(segs, total, size=210)}</div>{lst}''', 'gap: 12px; padding: 18px 16px')

def ov_total():
    kp = f'''<div class="lggrid5">
  {kpi('การปล่อย GHGs', '15.88 tCO₂e', 'การปล่อย GHGs ทั้งหมด (ขอบเขต 1–3)')}
  {kpi('ขอบเขตที่ 1', '76.53 %', '12.15 tCO₂e', scope_ic(S1, IC1))}
  {kpi('ขอบเขตที่ 2', '5.98 %', '0.95 tCO₂e', scope_ic(S2, IC2))}
  {kpi('ขอบเขตที่ 3', '17.49 %', '2.78 tCO₂e', scope_ic(S3, IC3))}
  {kpi('นอกขอบเขต', '6.13 %', '0.97 tCO₂e', scope_ic('#555555', ICO))}
</div>'''
    month = card(card_head('การปล่อย GHGs', f'<span style="display: flex; align-items: center; gap: 8px">{SORTI}{lgselect("แสดงเป็นกราฟ")}</span>') + stacked_month({0: [('ขอบเขตที่ 3', S3, 0.42)], 9: [('ขอบเขตที่ 1', S1, 12.15), ('ขอบเขตที่ 2', S2, 0.95), ('ขอบเขตที่ 3', S3, 2.36), ('นอกขอบเขต', OUT, 0.97)]}, 20, [0, 5, 10, 15, 20], [('ขอบเขตที่ 1', S1), ('ขอบเขตที่ 2', S2), ('ขอบเขตที่ 3', S3), ('นอกขอบเขต', OUT)]), 'gap: 18px; padding: 24px')
    donuts = f'''<div class="lggrid4">
  {scope_card('ขอบเขตที่ 1', S1, IC1, '12.15', [('การเผาไหม้แบบเคลื่อนที่ (บนถนน)', S1, '100.00%')])}
  {scope_card('ขอบเขตที่ 2', S2, IC2, '0.95', [('ไฟฟ้า', S2, '100.00%')])}
  {scope_card('ขอบเขตที่ 3', S3, IC3, '2.78', [('กิจกรรมที่เกี่ยวกับเชื้อเพลิงและพลังงาน', S3, '75.81%'), ('สินค้าและบริการที่ซื้อ', '#F7D08A', '24.19%')])}
  {scope_card('นอกขอบเขต', '#555555', ICO, '0.97', [('นอกขอบเขต', OUT, '100.00%')])}
</div>'''
    sortsel = f'<span style="display: flex; align-items: center; gap: 8px">{SORTI}{lgselect("มากไปน้อย")}</span>'
    assets = card(card_head('การปล่อยตามสินทรัพย์', sortsel) + hbars([('รถยนต์ กข 9886', 8.6), ('รถยนต์ กก 2221', 4.95), ('มิเตอร์ไฟฟ้า ชั้น 1', 1.25), ('กข 8888', 1.15), ('มิเตอร์น้ำ ชั้น 1', 0.7)], 9, [0, 1, 2, 3, 4, 5, 6, 7, 8, 9], label_w=130, h=20) + see_more(), 'gap: 14px; padding: 22px')
    sources = card(card_head('การปล่อยตามแหล่งที่มา', sortsel) + hbars([('Gasohol 95', 13.42), ('Gasohol E20', 1.16), ('Electricity; grid mix (MEA / PEA)', 1.11), ('Provincial Waterworks Authority (PWA)', 0.55), ('(Resell) Electricity; grid mix (MEA / PEA)', 0.08)], 14, [0, 2, 4, 6, 8, 10, 12, 14], label_w=130, h=20) + see_more(), 'gap: 14px; padding: 22px')
    biz = card(card_head('การปล่อยตามโครงสร้างธุรกิจ', f'<span style="display: flex; align-items: center; gap: 12px">{SORTI}{lgselect("มากไปน้อย")}{lgselect("ตามองค์กรย่อย")}</span>') + f'''<div style="display: flex; justify-content: flex-end; flex-wrap: wrap; gap: 10px 22px">{''.join(f'<span style="display: flex; align-items: center; gap: 8px; font-size: 13px"><span class="cbk">✓</span><span style="width: 14px; height: 14px; background: {c}"></span>{n}</span>' for n, c in [('ขอบเขตที่ 1', S1), ('ขอบเขตที่ 2', S2), ('ขอบเขตที่ 3', S3), ('นอกขอบเขต', OUT)])}</div>
<div style="display: flex; align-items: center; gap: 10px"><span style="flex: 0 0 150px; font-size: 12px; text-align: right">Locarb Banking HQ</span><div style="flex: 1; display: flex; height: 64px"><span style="width: {12.15 / 17 * 100:.2f}%; background: {S1}"></span><span style="width: {0.95 / 17 * 100:.2f}%; background: {S2}"></span><span style="width: {2.78 / 17 * 100:.2f}%; background: {S3}"></span><span style="width: {0.97 / 17 * 100:.2f}%; background: {OUT}"></span></div></div>
<div class="lgticks" style="margin-left: 160px">{''.join(f'<span>{i}</span>' for i in range(0, 18))}</div><div style="text-align: center; font-size: 12px; margin-left: 160px">tCO₂e</div>''' + see_more(), 'gap: 14px; padding: 22px')
    return page('ov_0', ov_filters() + '\n' + ov_tabs(0) + '\n' + body(kp, month, donuts, f'<div class="lggrid2">{assets}{sources}</div>', biz, pad='18px 40px 40px'), grey=True)

def ov_scope(idx, key, name, color, icd, pct, t, cats, months, assets, sources, amax, ticks):
    top = f'''<div style="display: grid; grid-template-columns: minmax(0, 300px) minmax(0, 1fr); gap: 18px">
  {kpi(name, pct + ' %', t + ' / 15.88 tCO₂e', scope_ic(color, icd))}
  {card('<div style="display: flex; flex-wrap: wrap; gap: 12px 48px">' + ''.join(f'<div style="display: flex; flex-direction: column; gap: 4px; min-width: 200px"><span style="font-size: 14px">{n}</span><strong style="font-size: 18px; font-weight: 600">{p}</strong><span style="font-size: 14px">{v}</span></div>' for n, c, p, v in cats) + '</div>', 'padding: 22px 28px')}
</div>'''
    segs = [(c, float(p.rstrip(' %'))) for n, c, p, v in cats]
    lst = ''.join(f'<div style="display: flex; align-items: center; gap: 10px; font-size: 13px; padding: 6px 0; border-bottom: 2px solid {c}"><span style="width: 10px; height: 18px; border-radius: 3px; background: {c}"></span><span style="flex: 1">{n}</span><span style="width: 80px; text-align: right">{p.replace(" ", "")}</span><span style="width: 110px; text-align: right; color: #9E9E9E">{v.split(" /")[0] if "/" in v else v}</span></div>' for n, c, p, v in cats)
    catcard = card(f'''<div style="display: flex; align-items: center; gap: 8px">{scope_ic(color, icd)}<span style="font-size: 15px; font-weight: 500">หมวดหมู่ใน{name}{INFO}</span></div>
<div style="display: flex; flex-wrap: wrap; gap: 24px 56px; align-items: center">{donut(segs, t, size=230)}<div style="flex: 1 1 380px; display: flex; flex-direction: column; gap: 8px"><div style="text-align: right; font-weight: 600">การปล่อย GHGs ทั้งหมด</div>{lst}</div></div>''', 'gap: 16px; padding: 24px')
    mon = card(card_head(f'การปล่อยใน{name}') + stacked_month(months, ticks[-1], ticks, [(n, c) for n, c, p, v in cats]), 'gap: 18px; padding: 24px')
    biz = card(card_head('การปล่อยตามโครงสร้างธุรกิจ', f'<span style="display: flex; align-items: center; gap: 12px">{SORTI}{lgselect("มากไปน้อย")}{lgselect("ตามองค์กรย่อย")}</span>') + hbars([('Locarb Banking HQ', float(t))], amax[0], amax[1], color=color, label_w=150, h=64) + see_more(), 'gap: 14px; padding: 22px')
    sortsel = f'<span style="display: flex; align-items: center; gap: 8px">{SORTI}{lgselect("มากไปน้อย")}</span>'
    a = card(card_head('การปล่อยตามสินทรัพย์', sortsel) + hbars(assets[0], assets[1], assets[2], label_w=120, h=22) + see_more(), 'gap: 14px; padding: 22px')
    so = card(card_head('การปล่อยตามแหล่งที่มา', sortsel) + hbars(sources[0], sources[1], sources[2], label_w=120, h=22) + see_more(), 'gap: 14px; padding: 22px')
    return page(key, ov_filters() + '\n' + ov_tabs(idx) + '\n' + body(top, catcard, mon, biz, f'<div class="lggrid2">{a}{so}</div>', pad='18px 40px 40px'), grey=True)

# ------------------------------------------------------------------ EMISSIONS: IMPORT
def ok_i(c, d):
    return f'<span style="display: inline-flex; width: 20px; height: 20px; border-radius: 999px; background: {c}; align-items: center; justify-content: center"><svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="3" stroke-linecap="round" aria-hidden="true"><path d="{d}"></path></svg></span>'
OK = ok_i(TEAL, 'M5 12l4 4 10-10'); WARN = ok_i('#E8912D', 'M12 6v8M12 18h.01'); ERR = ok_i('#D9453B', 'M7 7l10 10M17 7L7 17')
def em_import():
    rows = [('6', 'template_39_admin_1795418366709.xlsx', OK, '23 พ.ย. 2026', 'System Admin'), ('5', 'template_39_natthayakorn.m_1792397209436.xlsx', OK, '19 ต.ค. 2026', 'Natthayakorn'), ('4', 'template_39_natthayakorn.m_1792397209436.xlsx', WARN, '19 ต.ค. 2026', 'Natthayakorn'), ('3', 'template_39_natthayakorn.m_1792388879974.xlsx', OK, '19 ต.ค. 2026', 'Natthayakorn'), ('2', 'template_39_natthayakorn.m_1792397209436.xlsx', ERR, '19 ต.ค. 2026', 'Natthayakorn'), ('1', 'template_39_natthayakorn.m_1792397209436.xlsx', ERR, '19 ต.ค. 2026', 'Natthayakorn')]
    tr = [('<span style="font-size: 14px">⌄</span>', a, b, c, d, e, DOTS) for a, b, c, d, e in rows]
    tools = f'<div style="display: flex; flex-wrap: wrap; gap: 12px; align-items: center">{SEARCH}<div class="lgf" style="flex: 0 0 140px; height: 38px">{sel("ทั้งหมด")}</div><span style="flex: 1"></span>{btn("ดาวน์โหลดเทมเพลต", icon=FILEI)}{btn("อัปโหลดไฟล์", icon=FILEI)}</div>'
    return page('em_1', band([('เพิ่มข้อมูล', 'em_0'), ('นำเข้าข้อมูล', None)], 1) + '\n' + body(tools, table(['', 'ID', 'ชื่อไฟล์', 'สถานะ', 'วันที่อัปโหลด', 'อัปโหลดโดย', ''], tr, ['center', 'left', 'left', 'left', 'left', 'left', 'center'], ['60px', '60px', None, '110px', '160px', '180px', '60px']), pager(10, '1–6 จาก 6')))
FILEI = '<svg width="20" height="20" viewBox="0 0 24 24" aria-hidden="true"><path d="M6 2h8l5 5v13a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2z" fill="#FFFFFF"></path><path d="M12 11v6M9 14l3 3 3-3" stroke="#041F3F" stroke-width="1.8" fill="none" stroke-linecap="round"></path></svg>'

# ------------------------------------------------------------------ ECO-EFFICIENCY
def eco_dash():
    f = f'''<div style="display: flex; flex-wrap: wrap; gap: 14px; align-items: center">
  {fld('ประเภทองค์กร', sel('องค์กรย่อย'), '220px')}
  {fld('องค์กรย่อย', sel('Locarb Banking HQ'), '220px')}
  {fld('ตัวชี้วัด', sel('ประสิทธิภาพเชิงนิเวศเศรษฐกิจ 2026'), '260px')}
  {fld('ช่วงเวลา', sel('ม.ค. – ธ.ค. 2026'), '200px')}
  <span class="lgexp" title="ส่งออก"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="1.6" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2"></rect><path d="M12 9v6M9 12l3 3 3-3M3 9h18"></path></svg></span>
</div>'''
    kp = f'''<div class="lggrid3">
  {kpi('มูลค่าทางเศรษฐกิจ', '1,240.00', 'ล้านบาท · ม.ค. – ธ.ค. 2026')}
  {kpi('ผลกระทบสิ่งแวดล้อม', '15.88', 'tCO₂e · ขอบเขต 1–3')}
  {kpi('ประสิทธิภาพเชิงนิเวศเศรษฐกิจ', '78.09', 'ล้านบาท / tCO₂e · สูงขึ้น 12.4% จากปีฐาน')}
</div>'''
    vals = [(2024, 61.2), (2025, 69.5), (2026, 78.09)]
    bars = ''.join(f'<div style="flex: 1; display: flex; flex-direction: column; align-items: center; justify-content: flex-end; gap: 8px"><span style="font-size: 13px; font-weight: 600">{v}</span><span style="width: 56px; height: {v / 90 * 220:.0f}px; background: {TEAL if y == 2026 else "#9FD5CC"}; border-radius: 4px 4px 0 0"></span><span style="font-size: 13px">{y}{" (ปีฐาน)" if y == 2025 else ""}</span></div>' for y, v in vals)
    chart = card(card_head('แนวโน้มประสิทธิภาพเชิงนิเวศเศรษฐกิจ (ล้านบาท / tCO₂e)') + f'<div style="display: flex; gap: 24px; height: 280px; align-items: flex-end; padding: 0 40px; border-bottom: 1px solid #E0E0E0">{bars}</div><p style="margin: 0; font-size: 13px; color: #5B5B5B">ค่ายิ่งสูง หมายถึงสร้างมูลค่าทางเศรษฐกิจได้มากขึ้นต่อการปล่อย GHGs 1 ตัน</p>', 'gap: 16px; padding: 24px')
    return page('eco_0', band([('แดชบอร์ด', None), ('เพิ่มข้อมูล', 'eco_1')], 0) + '\n' + body(f, kp, chart))

def eco_add():
    tools = f'<div style="display: flex; flex-wrap: wrap; gap: 12px; align-items: center">{SEARCH}{fld("องค์กร / องค์กรย่อย", chips("Locarb Banking (บริษัทหลัก)", "Locarb Banking HQ", more="+2"), "420px")}<span style="flex: 1"></span>{btn("เพิ่มประสิทธิภาพเชิงนิเวศเศรษฐกิจ")}</div>'
    head = f'<thead><tr><th colspan="4" style="border-right: 1px solid #2A4565"></th><th colspan="3" style="text-align: center; border-right: 1px solid #2A4565">การปรับให้เป็นมาตรฐาน (Normalization)</th><th></th></tr></thead>'
    rows = [('EE-3', 'ม.ค. 2026 – ธ.ค. 2026', 'Locarb Banking HQ', 'ประสิทธิภาพเชิงนิเวศเศรษฐกิจ 2026', '1,240.00', '15.88', '78.09', '2025'), ('EE-2', 'ม.ค. 2025 – ธ.ค. 2025', 'Locarb Banking HQ', 'ประสิทธิภาพเชิงนิเวศเศรษฐกิจ 2026', '1,182.50', '17.02', '69.48', '2025'), ('EE-1', 'ม.ค. 2024 – ธ.ค. 2024', 'Locarb Banking HQ', 'ประสิทธิภาพเชิงนิเวศเศรษฐกิจ 2026', '1,105.30', '18.06', '61.20', '2025')]
    return page('eco_1', band([('แดชบอร์ด', 'eco_0'), ('เพิ่มข้อมูล', None)], 1) + '\n' + body(tools, table(['ID', 'ช่วงเวลา', 'องค์กร', 'ชื่อตัวชี้วัด', 'มูลค่าทางเศรษฐกิจ', 'ผลกระทบสิ่งแวดล้อม', 'ประสิทธิภาพเชิงนิเวศ', 'ปีฐาน'], rows, ['left', 'left', 'left', 'left', 'right', 'right', 'right', 'left'], head_extra=head), pager(50, '1–3 จาก 3')))

# ------------------------------------------------------------------ GOAL SETTING
GOALS = [('GS-004', '28/11/2026', 'Net Zero ภายในปี 2050', 'ปีฐาน', 'SBTi', '1-3', '2025', '2050', '90.00%', '13.32%', 'กำลังดำเนินการ'),
         ('GS-003', '15/11/2026', 'ความเข้มข้นการปล่อยต่อพนักงาน 0.0805 tCO₂e/คน', 'ปีฐาน', 'GHG Protocol', '1-2', '2025', '2028', '30.00%', '15.83%', 'กำลังดำเนินการ'),
         ('GS-002', '02/11/2026', 'ใช้ไฟฟ้าหมุนเวียน 100% (RE100)', 'ปีฐาน', 'RE100', '2', '2025', '2040', '100.00%', '7.00%', 'กำลังดำเนินการ'),
         ('GS-001', '28/10/2026', 'ลดการปล่อย Scope 1+2 ลง 42% ภายในปี 2030', 'ปีฐาน', 'SBTi', '1-2', '2025', '2030', '42.00%', '13.32%', 'กำลังดำเนินการ')]
def status_chip(t, ok=True):
    return f'<span style="font-size: 12px; padding: 3px 10px; border-radius: 999px; background: {"#E3F5EF" if ok else "#F2F2F2"}; color: {"#0B7A6D" if ok else "#5B5B5B"}; white-space: nowrap">{t}</span>'
def goal_dash():
    tools = f'<div style="display: flex; flex-wrap: wrap; gap: 12px; align-items: center"><div class="lgf" style="flex: 0 1 520px">{sel("GS-001 · ลดการปล่อย Scope 1+2 ลง 42% ภายในปี 2030")}</div><span style="flex: 1"></span>{btn("เพิ่มเป้าหมาย")}</div>'
    note = f'<div style="display: flex; align-items: center; gap: 10px; padding: 14px 18px; background: #F7F7F7; border-radius: 4px; font-size: 13px; color: {TEAL}"><span style="width: 18px; height: 18px; border-radius: 999px; border: 1.5px solid {TEAL}; display: inline-flex; align-items: center; justify-content: center; font-size: 11px">i</span><strong>หมายเหตุ:</strong> ระบบสามารถแสดงเป้าหมายได้สูงสุด 5 เป้าหมาย</div>'
    kp = f'''<div class="lggrid4">
  {kpi('ปีฐาน 2025', '18.40', 'tCO₂e · ขอบเขต 1–2')}
  {kpi('เป้าหมายปี 2030', '10.67', 'tCO₂e · ลดลง 42%')}
  {kpi('ค่าจริงปี 2026', '15.95', 'tCO₂e · ลดแล้ว 13.32%')}
  {kpi('ต้องลดเพิ่ม', '5.28', 'tCO₂e จากค่าจริงล่าสุด')}
</div>'''
    yrs = [2025, 2026, 2027, 2028, 2029, 2030]
    tgt = [18.4, 16.85, 15.31, 13.76, 12.22, 10.67]
    act = {2025: 18.4, 2026: 15.95}
    W, H, x0, y0 = 900, 260, 50, 20
    sx = lambda i: x0 + i * (W - x0 - 20) / 5
    sy = lambda v: y0 + (20 - v) / 12 * (H - y0 - 30)
    tp = ' '.join(f'{"M" if i == 0 else "L"}{sx(i):.1f} {sy(v):.1f}' for i, v in enumerate(tgt))
    ap = ' '.join(f'{"M" if i == 0 else "L"}{sx(yrs.index(y)):.1f} {sy(v):.1f}' for i, (y, v) in enumerate(act.items()))
    grid = ''.join(f'<line x1="{x0}" x2="{W - 20}" y1="{sy(v):.1f}" y2="{sy(v):.1f}" stroke="#EEEEEE"></line><text x="{x0 - 8}" y="{sy(v) + 4:.1f}" text-anchor="end" font-size="11" fill="#5B5B5B">{v}</text>' for v in [8, 12, 16, 20])
    xl = ''.join(f'<text x="{sx(i):.1f}" y="{H - 6}" text-anchor="middle" font-size="12" fill="#041F3F">{y}</text>' for i, y in enumerate(yrs))
    dots = ''.join(f'<circle cx="{sx(yrs.index(y)):.1f}" cy="{sy(v):.1f}" r="5" fill="{TEAL}"></circle>' for y, v in act.items())
    svg = f'<svg viewBox="0 0 {W} {H}" width="100%" height="{H}" role="img" aria-label="เส้นทางเป้าหมายเทียบค่าจริง" style="display: block">{grid}{xl}<path d="{tp}" fill="none" stroke="{NAVY}" stroke-width="2" stroke-dasharray="6 5"></path><path d="{ap}" fill="none" stroke="{TEAL}" stroke-width="3"></path>{dots}</svg>'
    leg = f'<div style="display: flex; gap: 22px; justify-content: flex-end; font-size: 13px"><span style="display: flex; align-items: center; gap: 8px"><span style="width: 22px; border-top: 2px dashed {NAVY}"></span>เป้าหมาย</span><span style="display: flex; align-items: center; gap: 8px"><span style="width: 22px; border-top: 3px solid {TEAL}"></span>ค่าจริง</span></div>'
    chart = card(card_head('ความคืบหน้าเทียบเป้าหมาย (tCO₂e)') + leg + svg, 'gap: 14px; padding: 24px')
    return page('gs_0', band([('แดชบอร์ด', None), ('เป้าหมาย', 'gs_1')], 0) + '\n' + body(tools, note, kp, chart))

def goal_list():
    tools = f'<div style="display: flex; gap: 12px; align-items: center">{SEARCH}<span style="flex: 1"></span>{btn("เพิ่มเป้าหมาย")}</div>'
    rows = [g[:10] + (status_chip(g[10]),) for g in GOALS]
    return page('gs_1', band([('แดชบอร์ด', 'gs_0'), ('เป้าหมาย', None)], 1) + '\n' + body(tools, table(['ID', 'อัปเดตล่าสุด', 'ชื่อเป้าหมาย', 'วิธีการ', 'มาตรฐาน', 'ขอบเขต', 'ปีเริ่มต้น', 'ปีเป้าหมาย', 'เป้าหมายการลด', 'ลดได้ถึงปัจจุบัน', 'สถานะ'], rows, ['left'] * 8 + ['right', 'right', 'center'], cb=True), pager(12, '1–4 จาก 4')))

# ------------------------------------------------------------------ REPORT
def act_btn(c, d):
    return f'<span style="display: inline-flex; width: 30px; height: 30px; border-radius: 999px; background: {c}; align-items: center; justify-content: center"><svg width="16" height="16" viewBox="0 0 24 24" aria-hidden="true"><path d="M6 2h8l5 5v13a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2z" fill="#FFFFFF"></path><path d="{d}" stroke="{c}" stroke-width="1.8" fill="none" stroke-linecap="round"></path></svg></span>'
XLS = act_btn(FE, 'M9 12l6 6M15 12l-6 6'); PDF = act_btn('#2D5DA8', 'M12 11v6M9 14l3 3 3-3')
UPL = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M12 15V4M8 8l4-4 4 4M4 15v3a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-3"></path></svg>'
def rep_page(key, idx, rows, rng):
    tools = f'<div style="display: flex; gap: 12px; align-items: center">{SEARCH}<span style="flex: 1"></span>{btn("สร้างรายงาน", icon=UPL)}</div>'
    return page(key, band([('คาร์บอนฟุตพริ้นท์องค์กร', None if idx == 0 else 'rp_0'), ('สรุป', None if idx == 1 else 'rp_1')], idx) + '\n' + body(tools, table(['ID', 'ช่วงเวลารายงาน', 'ชื่อรายงาน', 'ประเภทรายงาน', 'จำนวนดาวน์โหลด', 'ดาวน์โหลดล่าสุดโดย', 'สร้างโดย', ''], rows, ['left'] * 7 + ['right']), pager(50, rng)))

# ------------------------------------------------------------------ FINANCED EMISSIONS
FEI = ['M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z', 'M9 11a4 4 0 1 0 0-8 4 4 0 0 0 0 8zM2 21v-1a6 6 0 0 1 12 0v1M16 3.5a4 4 0 0 1 0 7.5M22 21v-1a6 6 0 0 0-4-5.7', 'M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8zM14 2v6h6M8 13h8M8 17h5']
def fe_band(i):
    return band([('แดชบอร์ด', None if i == 0 else 'fe_0'), ('ผู้กู้', None if i == 1 else 'fe_1'), ('รายงาน', None if i == 2 else 'fe_2')], i, icons=FEI)
def fe_kpi(label, big, unit, bg, fg, d, right=''):
    return card(f'<div style="display: flex; align-items: center; gap: 12px"><span style="width: 34px; height: 34px; border-radius: 999px; background: {bg}; color: {fg}; display: inline-flex; align-items: center; justify-content: center"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="{d}"></path></svg></span><span style="font-size: 15px; font-weight: 500; flex: 1">{label}{INFO}</span>{right}</div><div style="display: flex; align-items: baseline; gap: 6px"><strong style="font-size: 20px; font-weight: 600">{big}</strong><span style="font-size: 12px; color: #5B5B5B">{unit}</span></div>', 'gap: 14px; padding: 20px 22px')
def legrow(c, n, v, p):
    return f'<div style="display: flex; align-items: center; gap: 10px; font-size: 13px; padding: 5px 0"><span style="width: 11px; height: 11px; border-radius: 2px; background: {c}"></span><span style="flex: 1; font-weight: 500">{n}</span><strong style="font-weight: 600">{v}</strong><span style="color: #9E9E9E; width: 70px; text-align: right">{p}</span></div>'
def fe_dash():
    f = card(f'''<div style="display: flex; flex-wrap: wrap; gap: 12px; align-items: center">
  {fld('ปีที่รายงาน', CAL + '<span style="font-size: 15px">2025</span>', '160px')}
  {fld('ประเภทสินทรัพย์', sel('ทั้งหมด'), '170px')}
  {fld('ภาคธุรกิจ', sel('ทั้งหมด'), '200px')}
  {fld('สถานะการจดทะเบียน', sel('ทั้งหมด'), '200px')}
  {fld('ระดับคะแนนคุณภาพข้อมูล (DQS)', sel('ทั้งหมด'), '230px')}
  <span style="color: {TEAL}; font-weight: 500; padding: 0 8px">รีเซ็ต</span>
  <span class="lgexp" style="background: {FE}"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M12 4v11M8 11l4 4 4-4M4 20h16"></path></svg></span>
</div>''', 'padding: 14px 18px')
    sub = '<span style="font-size: 13px; color: #5B5B5B">สินเชื่อ 43 รายการ · ยอดคงค้างรวม 16.6B บาท</span>'
    kp = f'''<div class="lggrid3">
  {fe_kpi('การปล่อยจากการลงทุน', '5,086.95', 'tCO₂e', '#E3F5EF', FE, 'M12 3c5 2 7 6 7 10a7 7 0 0 1-14 0c0-4 2-8 7-10z')}
  {fe_kpi('ยอดคงค้าง', '16.6B', 'บาท', '#FFF1DC', '#E8912D', 'M4 6h16v12H4zM8 12h8')}
  {fe_kpi('ความเข้มข้น', '0.31', 'tCO₂e / ล้านบาท', '#F1E8FB', PUR, 'M4 20h16M7 16v-5M12 16V8M17 16v-8', '<span style="font-size: 12px">ต่อ <strong>ยอดคงค้าง</strong> ⌄</span>')}
</div>'''
    ac = card(card_head('การปล่อยตามประเภทสินทรัพย์') + f'<div style="display: flex; justify-content: center; padding: 8px 0">{donut([(FE, 95.37), (NAVY, 2.82), ("#4A3FD1", 1.81)], "5,086.95", size=240, hole=0.38)}</div>' + legrow(FE, 'สินเชื่อธุรกิจ', '4,851.44 tCO₂e', '(95.37%)') + legrow(NAVY, 'หุ้นและหุ้นกู้จดทะเบียน', '143.51 tCO₂e', '(2.82%)') + legrow('#4A3FD1', 'สินเชื่อโครงการ', '92 tCO₂e', '(1.81%)') + '<p style="margin: 0; font-size: 12px; color: #5B5B5B; line-height: 1.6">จัดกลุ่มการปล่อยก๊าซเรือนกระจกตามประเภทสินทรัพย์ ตามเกณฑ์และวิธีคำนวณของมาตรฐาน PCAF (Partnership for Carbon Accounting Financials)</p>', 'gap: 10px; padding: 22px')
    dqs = card(card_head('คะแนนคุณภาพข้อมูล') + f'<div style="display: flex; height: 34px; border-radius: 4px; overflow: hidden"><span style="width: 98.72%; background: #4A9BE0; color: #FFFFFF; font-size: 12px; display: flex; align-items: center; justify-content: center">98.72%</span><span style="width: 1.28%; background: #E8742D"></span></div>' + legrow(FE, 'คะแนน 1', '0', '(0%)') + legrow('#4A9BE0', 'คะแนน 2', '37', '(98.72%)') + legrow('#E8742D', 'คะแนน 4 · ประมาณการ (รายได้)', '1', '(1.28%)') + legrow('#9E9E9E', 'ไม่นำมาคำนวณ', '5', '(0%)'), 'gap: 10px; padding: 22px')
    cov = card(card_head('การเปิดเผยความครอบคลุม') + f'<div style="display: flex; height: 34px; border-radius: 4px; overflow: hidden"><span style="width: 100%; background: {FE}; color: #FFFFFF; font-size: 12px; display: flex; align-items: center; justify-content: center">100%</span></div>' + legrow(FE, 'นำมาคำนวณ', '38', '(100%)') + legrow('#9E9E9E', 'ไม่นำมาคำนวณ — ไม่มีข้อมูล ณ วันรายงาน', '5', '(0%)'), 'gap: 10px; padding: 22px')
    sectors = [('เกษตรกรรม ป่าไม้ และประมง', 4580), ('การผลิต', 420), ('ไฟฟ้า ก๊าซ ไอน้ำ', 60), ('ก่อสร้าง', 14), ('เหมืองแร่', 6), ('ค้าส่งและค้าปลีก', 4), ('ที่พักและอาหาร', 2), ('น้ำประปา ของเสีย', 1), ('ขนส่งและคลังสินค้า', 1), ('อสังหาริมทรัพย์', 1), ('ข้อมูลและการสื่อสาร', 1), ('บริการสนับสนุน', 1)]
    cols = ''.join(f'<div style="flex: 1; display: flex; flex-direction: column; align-items: center; gap: 8px; min-width: 0"><div style="height: 220px; display: flex; align-items: flex-end; width: 100%; justify-content: center"><span title="{n}" style="width: 70%; max-width: 58px; height: {max(1, v / 5000 * 220):.0f}px; background: {FE}"></span></div><span style="font-size: 11px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; max-width: 100%" title="{n}">{n}</span></div>' for n, v in sectors)
    yt = ''.join(f'<span style="position: absolute; right: 0; bottom: {v / 5000 * 220 + 24:.0f}px; transform: translateY(50%); font-size: 11px">{v:,}</span>' for v in [0, 1000, 2000, 3000, 4000, 5000])
    sec = card(card_head('การปล่อยตามภาคธุรกิจ', f'<span style="display: inline-flex; border: 1px solid #DADADA; border-radius: 6px; overflow: hidden; font-size: 13px"><span style="background: {FE}; color: #FFFFFF; padding: 6px 12px">การปล่อยจากการลงทุน</span><span style="padding: 6px 12px">ความเข้มข้น</span></span>') + f'<div style="display: flex; gap: 10px"><div style="position: relative; width: 44px; flex: 0 0 44px"><span style="position: absolute; top: -16px; right: 0; font-size: 12px">tCO₂e</span>{yt}</div><div style="flex: 1; display: flex; gap: 4px; border-left: 1px solid #E6E6E6; border-bottom: 1px solid #E6E6E6; padding-left: 6px">{cols}</div></div><p style="margin: 0; font-size: 13px; color: #5B5B5B">ภาคเกษตรกรรม ป่าไม้ และประมง มีการปล่อยสูงที่สุด · 3 ภาคแรกรวมกัน 98.5% ของทั้งหมด</p>', 'gap: 14px; padding: 22px')
    return page('fe_0', fe_band(0) + '\n' + body(f, sub, kp, f'<div class="lggrid2" style="align-items: start">{ac}<div style="display: flex; flex-direction: column; gap: 18px">{dqs}{cov}</div></div>', sec, pad='18px 40px 40px'), grey=True)

BORR = [('A - เกษตรกรรม ป่าไม้ และประมง', [('LO-CARB', '0-1055-64164-19-9', '0', '—', False), ('Udon Agro Co.', '0105000020005', '1', '3,761.73 tCO₂e', True)]),
        ('B - เหมืองแร่และเหมืองหิน', [('Saraburi Stone Co.', '0105000015001', '1', '1,330.62 tCO₂e', True), ('Songkhla Energy PCL', '0105000021001', '1', '5.65 tCO₂e', True)]),
        ('C - การผลิต', [('Bangkok Foods Co.', '0105000002007', '2', '4.44 tCO₂e', True), ('Chiangmai Ceramics Co.', '0105000006002', '5', '30.72 tCO₂e', True), ('Eastern Seaboard Refinery PCL', '0105000023004', '1', '29.17 tCO₂e', True), ('Gulf Petrochem PCL', '0105000007009', '1', '8.02 tCO₂e', True), ('Hatyai Rubber PCL', '0105000014005', '1', '1,510.89 tCO₂e', True), ('Korat Textiles Co.', '0105000013009', '1', '54.17 tCO₂e', True), ('Lampang Glass Co.', '0105000017004', '1', '64.32 tCO₂e', True), ('Map Ta Phut Chemicals PCL', '0105000019007', '1', '15.31 tCO₂e', True)])]
EYE = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#041F3F" stroke-width="1.8" aria-hidden="true"><path d="M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12z"></path><circle cx="12" cy="12" r="3"></circle></svg>'
def fe_borrowers():
    subt = f'<div style="display: flex; gap: 22px; border-bottom: 1px solid #E0E0E0; font-size: 14px"><span style="padding: 8px 6px; color: {TEAL}; border-bottom: 2px solid {TEAL}; font-weight: 500">ภาพรวม</span><span style="padding: 8px 6px; color: #5B5B5B">สินเชื่อทั้งหมด</span></div>'
    head = f'<div style="display: flex; align-items: center; gap: 12px; flex-wrap: wrap"><strong style="flex: 1; font-size: 16px; font-weight: 600">ภาพรวมพอร์ตสินเชื่อ ปีที่รายงาน 2025</strong><span style="font-size: 13px">ปีที่รายงาน</span>{fld("", CAL + "<span>2025</span>" + CHEV, "130px")}</div>'
    kp = f'''<div class="lggrid4">
  {fe_kpi('ผู้กู้ทั้งหมด', '34', '', '#E3F5EF', FE, 'M9 11a4 4 0 1 0 0-8 4 4 0 0 0 0 8zM2 21v-1a6 6 0 0 1 12 0v1')}
  {fe_kpi('ยอดคงค้างรวม', '16.6B', 'บาท', '#E6EEFB', '#2D5DA8', 'M4 7h16v12H4zM9 7V5h6v2')}
  {fe_kpi('การปล่อยจากการลงทุนรวม', '5,086.95', 'tCO₂e', '#FFF1DC', '#E8912D', 'M5 5h14v14H5zM9 12h6')}
  {fe_kpi('คะแนนคุณภาพข้อมูลเฉลี่ย', '2.03', '', '#FCE6EE', '#D6457A', 'M6 20V12M12 20V6M18 20v-9')}
</div>'''
    tools = f'<div style="display: flex; flex-wrap: wrap; gap: 10px; align-items: center"><span class="lgsbox" style="width: 240px; justify-content: flex-start; gap: 8px; padding: 0 10px"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#9E9E9E" stroke-width="1.8" aria-hidden="true"><circle cx="11" cy="11" r="7"></circle><path d="M20 20l-3.5-3.5"></path></svg><span style="font-size: 13px; color: #9E9E9E">ค้นหาจากชื่อหรือเลขผู้เสียภาษี</span></span><div class="lgf" style="flex: 0 0 140px; height: 38px">{sel("ภาคธุรกิจ")}</div><div class="lgf" style="flex: 0 0 160px; height: 38px">{sel("ประเภทผู้กู้")}</div><div class="lgf" style="flex: 0 0 160px; height: 38px">{sel("สถานะผู้กู้")}</div><span style="flex: 1"></span><span style="border: 1px solid {NAVY}; border-radius: 4px; padding: 8px 18px; font-size: 14px">รีเซ็ต</span>{btn("เพิ่มผู้กู้", icon="<span style='font-size: 18px'>+</span>", color=FE)}</div>'
    trs = ''
    for grp, rows in BORR:
        trs += f'<tr><td colspan="7" style="background: #556B82; color: #FFFFFF; font-weight: 500">⌄ &nbsp;{grp}<span style="float: right; background: rgba(255,255,255,0.25); padding: 1px 8px; border-radius: 6px; font-size: 12px">{len(rows) if not grp.startswith("C") else 17}</span></td></tr>'
        for n, tax, l, e, act in rows:
            st = f'<span style="color: {TEAL}">● ใช้งาน</span>' if act else '<span style="color: #9E9E9E">● ไม่ใช้งาน</span>'
            trs += f'<tr><td>{n}</td><td>{tax}</td><td>นิติบุคคล</td><td>{l}</td><td>{e}</td><td>{st}</td><td style="text-align: center">{EYE}</td></tr>'
    tbl = f'<div class="lgtw"><table class="lgtb"><thead><tr><th>ผู้กู้ ⇅</th><th>เลขประจำตัวผู้เสียภาษี</th><th>ประเภทผู้กู้</th><th>สินเชื่อที่ใช้งาน</th><th>การปล่อยจากการลงทุนรวม</th><th>สถานะผู้กู้</th><th style="text-align: center">การดำเนินการ</th></tr></thead><tbody>{trs}</tbody></table></div>'
    return page('fe_1', fe_band(1) + '\n' + body(subt, head, kp, card(tools + tbl + pager(50, '1–34 จาก 34'), 'gap: 14px; padding: 18px'), pad='18px 40px 40px'), grey=True)

def fe_report():
    subt = f'<div style="display: flex; gap: 22px; border-bottom: 1px solid #E0E0E0; font-size: 14px"><span style="padding: 8px 6px; color: {TEAL}; border-bottom: 2px solid {TEAL}; font-weight: 500">สร้างรายงาน</span><span style="padding: 8px 6px; color: #5B5B5B">ประวัติ</span></div>'
    f = card(f'''<div style="display: flex; flex-wrap: wrap; gap: 16px; align-items: center">
  {fld('ปีที่รายงาน', sel('2025'), '160px')}
  {fld('ภาคธุรกิจ', sel('ทั้งหมด'), '340px')}
  <div style="display: flex; flex-direction: column; gap: 4px"><span style="font-size: 11px; color: #5B5B5B">รูปแบบไฟล์</span><span style="display: flex; gap: 18px; font-size: 14px"><span style="display: flex; gap: 6px; align-items: center"><span class="cbk">✓</span>Excel (.xlsx)</span><span style="display: flex; gap: 6px; align-items: center"><span class="cbk">✓</span>PDF (.pdf)</span></span></div>
  <span style="flex: 1"></span>{btn("สร้างรายงาน", icon="")}
</div>''', 'padding: 16px 18px')
    cover = card(f'''<div style="display: flex; align-items: center; gap: 10px; font-size: 14px"><span style="color: {TEAL}">ส่วนที่ 1</span><span style="color: #C4C4C4">|</span><strong style="flex: 1; font-weight: 500">ปก</strong><span>⌃</span></div>
<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 16px 24px; font-size: 13px">''' + ''.join(f'<div style="display: flex; flex-direction: column; gap: 4px"><span style="color: #5B5B5B; font-size: 12px">{k}</span><strong style="font-weight: 600">{v}</strong></div>' for k, v in [('สถาบัน', 'Locarb Banking'), ('ช่วงเวลารายงาน', '2025-01-01 – 2025-12-31'), ('วิธีการ', 'PCAF Standard 2022 (basic)'), ('การปล่อยจากการลงทุนรวม', '5,086.95 tCO₂e'), ('ยอดคงค้าง', '16.6B บาท'), ('ความครอบคลุม', '100%'), ('คะแนนคุณภาพข้อมูลถ่วงน้ำหนัก (DQS)', '2.03 / 5'), ('วันที่สร้าง', '04 ธ.ค. 2026')]) + '</div>', 'gap: 18px; padding: 18px 22px')
    secs = ''.join(card(f'<div style="display: flex; align-items: center; gap: 10px; font-size: 14px"><span style="color: {TEAL}">ส่วนที่ {i}</span><span style="color: #C4C4C4">|</span><strong style="flex: 1; font-weight: 500">{n}</strong><span>›</span></div>', 'padding: 16px 22px') for i, n in enumerate(['การปล่อยจากการลงทุนแบบสัมบูรณ์', 'ความเข้มข้นของการปล่อย', 'การเปิดเผยความครอบคลุม', 'คะแนนคุณภาพข้อมูล (DQS)', 'การปล่อยตามภาคธุรกิจ (ISIC)', 'วิธีการ', 'ช่องว่างข้อมูล', 'เชิงอรรถ'], start=2))
    return page('fe_2', fe_band(2) + '\n' + body(subt, f, cover, secs, gap=12, pad='18px 40px 40px'), grey=True)

# ------------------------------------------------------------------ SETTINGS
def toggle(on=True):
    return f'<span style="display: inline-block; width: 34px; height: 14px; border-radius: 999px; background: {"#8ACFC4" if on else "#D6D6D6"}; position: relative; vertical-align: middle"><span style="position: absolute; top: -3px; {"right: -2px" if on else "left: -2px"}; width: 20px; height: 20px; border-radius: 999px; background: {TEAL if on else "#F5F5F5"}; box-shadow: 0 1px 2px rgba(0,0,0,0.3)"></span></span>'
def st_templates():
    tools = f'<div style="display: flex; gap: 12px; align-items: center">{SEARCH}<span style="flex: 1"></span>{btn("สร้างกิจกรรมรายเดือน", color=FE)}{btn("เพิ่มรูปแบบกิจกรรม")}</div>'
    gen = lambda d: f'<span style="display: inline-flex; flex-direction: column; align-items: center; gap: 2px">{status_chip("สร้างแล้ว")}<span style="font-size: 11px; color: #9E9E9E">{d}</span></span>'
    rows = [('AT-2', toggle(), '2026', 'Locarb Banking HQ', 'Locarb Banking Site', 'มิเตอร์ไฟฟ้า ชั้น 1', 'พลังงาน', '(Resell) Electricity; grid mix (MEA / PEA)', 'kWh', gen('23/11/2026'), '—'), ('AT-1', toggle(), '2026', 'Locarb Banking HQ', 'Locarb Banking Site', 'มิเตอร์น้ำ ชั้น 1', 'น้ำ', 'Provincial Waterworks Authority (PWA)', 'm³', gen('19/10/2026'), '—')]
    return page('st_0', body(tools, table(['ID', 'รายเดือน', 'ปี', 'องค์กรย่อย', 'ไซต์', 'สินทรัพย์', 'กลุ่มการปล่อย', 'แหล่งที่มา', 'หน่วย', 'สถานะกิจกรรม', 'หมายเหตุ'], rows, ['left'] * 9 + ['center', 'left']), pager(50, '1–2 จาก 2'), pad='28px 40px 40px'))
def st_econ():
    tools = f'<div style="display: flex; gap: 12px; align-items: center">{SEARCH}<span style="flex: 1"></span>{btn("เพิ่มตัวชี้วัดทางเศรษฐกิจ")}</div>'
    rows = [('EI-1', 'Eco-Eff 2026', 'ประสิทธิภาพเชิงนิเวศเศรษฐกิจ 2026', 'ล้านบาท', '<span class="cbk">✓</span>', toggle(True))]
    return page('st_1', body(tools, table(['ID', 'ชื่อตัวชี้วัด (อังกฤษ)', 'ชื่อตัวชี้วัด (ไทย)', 'หน่วย', 'ปีฐาน', 'เปิดใช้งาน'], rows, ['left'] * 4 + ['center', 'center']), pager(50, '1–1 จาก 1'), pad='28px 40px 40px'))
def st_files():
    tools = f'<div style="display: flex; flex-wrap: wrap; gap: 14px; align-items: center">{fld("องค์กรย่อย", chips("Locarb Banking HQ", "สาขาโล-คาร์บ", more="+1"), "380px")}{fld("ปี", CAL + "<span>2026</span>", "200px")}{fld("ประเภท", sel("ไฟล์ทั้งหมด"), "200px")}{SEARCH}</div>'
    files = [('ใบแจ้งค่าไฟฟ้า_ต.ค.2026.pdf', 'PDF', '184.20 KB', '25 พ.ย. 2026', '25 พ.ย. 2026'), ('ใบเสร็จน้ำมัน_กข9886_ต.ค.png', 'IMAGE', '9.67 KB', '25 พ.ย. 2026', '23 พ.ย. 2026'), ('ใบเสร็จน้ำมัน_กก2221_ต.ค.png', 'IMAGE', '9.67 KB', '23 พ.ย. 2026', '23 พ.ย. 2026'), ('ใบแจ้งค่าน้ำ_ก.ย.2026.pdf', 'PDF', '96.04 KB', '19 ต.ค. 2026', '19 ต.ค. 2026'), ('template_39_activities.xlsx', 'EXCEL', '22.31 KB', '19 ต.ค. 2026', '19 ต.ค. 2026')]
    rows = [(f'<span style="text-decoration: underline">{n}</span>', t, s, 'Locarb Banking HQ', u, d, DOTS) for n, t, s, u, d in files]
    return page('st_2', body(tools, table(['ชื่อไฟล์', 'ประเภท', 'ขนาด', 'องค์กรย่อย', 'อัปเดตล่าสุด', 'วันที่อัปโหลด', ''], rows, ['left', 'left', 'right', 'left', 'left', 'left', 'center'], cb=True), pager(50, '1–5 จาก 5'), pad='28px 40px 40px'))
def av(t):
    return f'<span style="display: inline-flex; width: 32px; height: 32px; border-radius: 999px; background: #F2F2F2; color: #8A8A8A; align-items: center; justify-content: center; margin-right: 10px; vertical-align: middle">{t}</span>'
def st_access():
    tools = f'<div style="display: flex; flex-wrap: wrap; gap: 12px; align-items: center"><div class="lgf" style="flex: 0 1 380px; height: 40px">{sel("ทุกองค์กร")}</div><div class="lgf" style="flex: 0 0 130px; height: 40px">{sel("ทุกบทบาท")}</div><div class="lgf" style="flex: 0 0 130px; height: 40px">{sel("ทุกสถานะ")}</div><span style="flex: 1"></span>{btn("เชิญสมาชิกใหม่")}</div>'
    act = status_chip('เปิดใช้งาน')
    adm = table(['ชื่อที่แสดง', 'อีเมล', 'บทบาท', 'สถานะ'], [(av('SA') + 'System Admin (คุณ)', 'admin@locarb.green', 'ผู้ดูแลระบบ', act), (av('LB') + 'Locarb Banking Admin', 'admin.banking@locarb.green', 'ผู้ดูแลระบบ', act), (av('Na') + 'Natthayakorn', 'natthayakorn@locarb.green', 'ผู้ดูแลระบบ', act)])
    usr = table(['ชื่อที่แสดง', 'อีเมล', 'บทบาท', 'สถานะ'], [(av('วส') + 'วิภา ส.', 'wipa.s@locarb.green', 'ผู้บันทึกข้อมูล', act), (av('ธก') + 'ธนา ก.', 'thana.k@locarb.green', 'ผู้ตรวจสอบ', act), (av('สร') + 'สุภาพร ร.', 'supaporn.r@locarb.green', 'ผู้บันทึกข้อมูล (สาขาโล-คาร์บ)', act)])
    h = lambda t: f'<div style="border-left: 3px solid {NAVY}; padding-left: 8px; font-size: 17px; font-weight: 600">{t}</div>'
    tabs = band([('สมาชิก', None), ('บทบาทและสิทธิ์', None)], 0)
    return page('st_3', tabs + '\n' + body(tools, h('ผู้ดูแลระบบ'), adm, pager(10, '1–3 จาก 3'), h('ผู้ใช้'), usr, pager(10, '1–3 จาก 3'), pad='20px 40px 40px'))
def st_biz():
    B = lambda d: f'<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="{d}"></path></svg>'
    org = 'M3 21h18M5 21V7l7-4v18M19 21V11l-7-3'; site = 'M12 21s-7-6-7-11a7 7 0 0 1 14 0c0 5-7 11-7 11zM12 12a2 2 0 1 0 0-4 2 2 0 0 0 0 4z'
    tree = [(0, org, 'Locarb Banking', True), (1, org, 'Locarb Banking HQ', False), (2, site, 'Locarb Banking Site', False), (1, org, 'สาขาโล-คาร์บ', False), (2, site, 'อาคาร 1', False), (2, site, 'อาคารหลัก', False), (1, org, 'สาขาอุตรดิตถ์', False), (2, site, 'อาคารหลัก', False)]
    t = ''.join(f'<div style="display: flex; align-items: center; gap: 8px; padding: 7px 10px; margin-left: {lv * 18}px; border-radius: 4px; font-size: 13px; background: {TEAL if on else "transparent"}; color: {"#FFFFFF" if on else NAVY}">{B(d)}<span style="flex: 1">{n}</span>{"⋮" if on else ""}</div>' for lv, d, n, on in tree)
    inp = lambda l, v, dis=False: f'<label style="display: flex; flex-direction: column; gap: 8px; font-size: 14px; font-weight: 600">{l}<span style="height: 34px; border: 1px solid #C4C4C4; border-radius: 4px; padding: 0 10px; display: flex; align-items: center; font-weight: 400; font-size: 13px; background: {"#EDEDED" if dis else "#FFFFFF"}">{v}</span></label>'
    form = f'''<div style="display: flex; flex-direction: column; gap: 20px; padding: 18px 22px; flex: 1">
  <div class="lgtabs" style="border: 1px solid #E0E0E0"><button style="background: {TEAL}; color: #FFFFFF">โปรไฟล์</button><button style="background: #FFFFFF; color: {NAVY}">สินทรัพย์</button></div>
  <div style="display: flex; align-items: center; gap: 16px"><span style="width: 90px; height: 90px; border-radius: 999px; background: #C9C9C9; color: #FFFFFF; font-size: 32px; display: flex; align-items: center; justify-content: center">LB</span><div><strong style="font-weight: 600">โลโก้องค์กร</strong><div style="font-size: 12px; color: #5B5B5B">โลโก้จะแสดงในโปรไฟล์และรายงานของคุณ</div></div></div>
  <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(min(300px, 100%), 1fr)); gap: 18px 28px; max-width: 760px">{inp("ชื่อองค์กรที่แสดง *", "Locarb Banking")}{inp("รหัสองค์กร", "39", True)}{inp("ชื่อองค์กร (ภาษาอังกฤษ) *", "Locarb Banking")}{inp("ชื่อองค์กร (ภาษาไทย) *", "Locarb Banking")}{inp("ประเภทอุตสาหกรรม (ไม่บังคับ)", "การเงินและการธนาคาร")}</div>
  <span style="flex: 1"></span><span class="lgbtn" style="justify-content: center">บันทึก</span>
</div>'''
    return page('st_4', body(f'<div style="display: flex; flex-wrap: wrap; gap: 18px; align-items: stretch"><div style="flex: 0 0 260px; border: 1px solid #E0E0E0; border-radius: 6px; padding: 12px; display: flex; flex-direction: column; gap: 2px; min-height: 560px">{t}</div><div style="flex: 1 1 520px; border: 1px solid #E0E0E0; border-radius: 6px; display: flex">{form}</div></div>', pad='24px 40px 40px'))
def st_api():
    tools = f'<div style="display: flex; gap: 12px; align-items: center">{SEARCH}<span style="flex: 1"></span>{btn("สร้าง API Key")}</div>'
    rows = [('ERP Integration', 'ส่งข้อมูลค่าไฟรายเดือนจากระบบบัญชี', '12/09/2026', 'System Admin', status_chip('ใช้งาน'), '20/11/2026', 'System Admin', '03/12/2026 · 08:15')]
    return page('st_5', body(tools, table(['ชื่อบริการ', 'คำอธิบาย', 'วันที่สร้าง', 'สร้างโดย', 'สถานะ', 'อัปเดตล่าสุด', 'อัปเดตโดย', 'ใช้งานล่าสุด'], rows), pager(100, '1–1 จาก 1'), pad='28px 40px 40px'))

out = [ov_total(),
       ov_scope(1, 'ov_1', 'ขอบเขตที่ 1', S1, IC1, '76.53', '12.15', [('การเผาไหม้แบบเคลื่อนที่ (บนถนน)', S1, '100.00 %', '12.15 / 12.15 tCO₂e')], {9: [('ขอบเขตที่ 1', S1, 12.15)]}, ([('รถยนต์ กข 9886', 7.1), ('รถยนต์ กก 2221', 4.1), ('กข 8888', 0.95)], 8, list(range(0, 9))), ([('Gasohol 95', 11.3), ('Gasohol E20', 0.85)], 12, [0, 2, 4, 6, 8, 10, 12]), (12.5, [0, 2, 4, 6, 8, 10, 12]), [0, 5, 10, 15]),
       ov_scope(2, 'ov_2', 'ขอบเขตที่ 2', S2, IC2, '5.98', '0.95', [('ไฟฟ้า', S2, '100.00 %', '0.95 / 0.95 tCO₂e')], {9: [('ไฟฟ้า', S2, 0.95)]}, ([('มิเตอร์ไฟฟ้า ชั้น 1', 0.95)], 1.0, [0, 0.2, 0.4, 0.6, 0.8, 1.0]), ([('Electricity; grid mix (MEA / PEA)', 0.95)], 1.0, [0, 0.2, 0.4, 0.6, 0.8, 1.0]), (1.0, [0, 0.2, 0.4, 0.6, 0.8, 1.0]), [0, 0.5, 1.0]),
       ov_scope(3, 'ov_3', 'ขอบเขตที่ 3', S3, IC3, '17.49', '2.78', [('กิจกรรมที่เกี่ยวกับเชื้อเพลิงและพลังงาน', S3, '75.81 %', '2.11 / 2.78 tCO₂e'), ('สินค้าและบริการที่ซื้อ', '#F7D08A', '24.19 %', '0.67 / 2.78 tCO₂e')], {0: [('สินค้าและบริการที่ซื้อ', '#F7D08A', 0.42)], 9: [('กิจกรรมที่เกี่ยวกับเชื้อเพลิงและพลังงาน', S3, 2.11), ('สินค้าและบริการที่ซื้อ', '#F7D08A', 0.25)]}, ([('รถยนต์ กข 9886', 1.5), ('รถยนต์ กก 2221', 0.85), ('มิเตอร์น้ำ ชั้น 1', 0.27), ('มิเตอร์ไฟฟ้า ชั้น 1', 0.16)], 1.6, [0, 0.4, 0.8, 1.2, 1.6]), ([('Gasohol 95', 2.11), ('Provincial Waterworks Authority (PWA)', 0.42), ('Electricity; grid mix (MEA / PEA)', 0.25)], 2.4, [0, 0.4, 0.8, 1.2, 1.6, 2.0, 2.4]), (3.0, [0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0]), [0, 1, 2, 3]),
       em_import(), eco_dash(), eco_add(), goal_dash(), goal_list(),
       rep_page('rp_0', 0, [('RET-4', 'ม.ค. 2026 – ธ.ค. 2026', 'รายงาน GHGs 2026 ครั้งที่ 1', 'tgo', '1', 'System Admin', 'System Admin', XLS + ' ' + PDF), ('RET-3', 'ม.ค. 2026 – ธ.ค. 2026', 'Lo-carb HQ Report', 'tgo', '1', 'Natthayakorn', 'Natthayakorn', XLS + ' ' + PDF)], '1–2 จาก 2'),
       rep_page('rp_1', 1, [('RES-1', 'ม.ค. 2026 – พ.ย. 2026', 'รายงาน GHG', 'summary', '1', 'System Admin', 'System Admin', XLS)], '1–1 จาก 1'),
       fe_dash(), fe_borrowers(), fe_report(),
       st_templates(), st_econ(), st_files(), st_access(), st_biz(), st_api()]
open('legacy.html', 'w').write('\n'.join(out))
print('pages', len(out), 'bytes', sum(len(x) for x in out))
