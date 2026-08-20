import json 

def det_item(nome, dose, k, p, c, g, f, is_total=False, is_real=None):
    cls = 'det-item total' if is_total else 'det-item'
    if is_total:
        nome_tag = '<strong>Totale</strong>'
        badge = ''
    else:
        badge_cls = 'real-data' if is_real else 'est-data'
        badge_sym = '✓' if is_real else '~'
        badge = f'<span class="{badge_cls}">{badge_sym}</span> '
        nome_tag = nome
    return f'''        <div class="{cls}">
          <div class="det-nome-row"><span class="det-nome">{badge}{nome_tag}</span><span class="det-dose">{dose}</span></div>
          <div class="det-valori">
            <span class="det-val"><span class="lbl">K</span><span class="num">{k}</span></span>
            <span class="det-val"><span class="lbl">P</span><span class="num">{p}</span></span>
            <span class="det-val"><span class="lbl">C</span><span class="num">{c}</span></span>
            <span class="det-val"><span class="lbl">G</span><span class="num">{g}</span></span>
            <span class="det-val"><span class="lbl">F</span><span class="num">{f}</span></span>
          </div>
        </div>'''

def det_panel(items):
    has_est = any('est-data' in i for i in items)
    note = '\n        <div class="det-note">~ Valori da fonti standard di riferimento</div>' if has_est else ''
    return '<div class="dettagli-panel">\n' + '\n'.join(items) + note + '\n      </div>'

def macro_row(k, p, c, g, f):
    return f'''    <div class="pasto-macro-row">
      <div class="pasto-macro-pill">K <span>{k}</span></div>
      <div class="pasto-macro-pill">P <span>{p}</span></div>
      <div class="pasto-macro-pill">C <span>{c}</span></div>
      <div class="pasto-macro-pill">G <span>{g}</span></div>
      <div class="pasto-macro-pill">F <span>{f}</span></div>
    </div>'''

def alt_item(prep, nome, ingredienti, prep_cls='verde', prep_t='5 min'):
    """ingredienti: list of (nome, dose, k, p, c, g, f, is_real)"""
    tk = round(sum(float(str(i[2]).replace('~','')) for i in ingredienti))
    tp = round(sum(float(str(i[3]).replace('g','').replace('~','')) for i in ingredienti), 1)
    tc = round(sum(float(str(i[4]).replace('g','').replace('~','')) for i in ingredienti), 1)
    tg = round(sum(float(str(i[5]).replace('g','').replace('~','')) for i in ingredienti), 1)
    tf = round(sum(float(str(i[6]).replace('g','').replace('~','')) for i in ingredienti), 1)
    data = {
        'nome': nome,
        'prep_cls': prep_cls,
        'prep_t': prep_t,
        'ingredienti': [{'n':i[0],'d':i[1],'k':str(i[2]),'p':str(i[3]),'c':str(i[4]),'g':str(i[5]),'f':str(i[6]),'r':i[7]} for i in ingredienti],
        'k': str(tk), 'p': f'{tp}g', 'c': f'{tc}g', 'g': f'{tg}g', 'f': f'{tf}g'
    }
    chips = ''.join([f'<div class="alt-chip">{lbl} <span>{val}</span></div>'
                     for lbl, val in [('K',data['k']),('P',data['p']),('C',data['c']),('G',data['g'])]])
    data_attr = json.dumps(data, ensure_ascii=False).replace("'", "&#39;")
    return f'''      <div class="alt-item" onclick="selectAlt(this)" data-alt='{data_attr}'>
        <span class="alt-prep">{prep}</span>
        <div class="alt-info">
          <div class="alt-name">{nome}</div>
          <div class="alt-chips">{chips}</div>
        </div>
      </div>'''

def pasto(icon, title, prep_cls, prep_t, mk, mp, mc, mg, mf, alimenti,
          dettagli=None, alternative=None, note=None):
    det_html = ''
    if dettagli:
        det_html = f'''    <button class="dettagli-toggle" onclick="toggleDettagli(this)">📋 <span class="det-label">Dettagli alimenti</span> <span class="det-arrow" style="margin-left:auto">▼</span></button>
    {det_panel(dettagli)}'''
    alt_html = ''
    if alternative:
        items = '\n'.join(alternative)
        alt_html = f'''    <button class="alt-toggle" onclick="toggleAlt(this)">🔄 Alternative <span style="margin-left:auto">▼</span></button>
    <div class="alt-panel">
{items}
    </div>
    <button class="ripristina-btn" onclick="ripristinaAlt(this)">↩ Ripristina pasto originale</button>'''
    note_html = f'    <div class="note-box">{note}</div>\n' if note else ''
    return f'''  <div class="pasto-card">
    <div class="pasto-header">
      <span class="pasto-icon">{icon}</span>
      <div class="pasto-info"><div class="pasto-title">{title}</div></div>
      <span class="prep-badge {prep_cls}">⏱ {prep_t}</span>
    </div>
{macro_row(mk,mp,mc,mg,mf)}
{note_html}    <div class="pasto-alimenti">{alimenti}</div>
{det_html}
{alt_html}
  </div>'''

def day_panel(idx, nome, badge_cls, badge_txt, kcal, prot, carbo, grassi,
              kcal_col, prot_col, carbo_col, grassi_col, pasti_html):
    return f'''<div class="day-panel" id="panel-{idx}">
  <div class="day-header"><h2>{nome}</h2><span class="badge {badge_cls}" id="badge-{idx}">{badge_txt}</span></div>
  <div class="macros-bar">
    <div class="macro"><div class="val" style="color:{kcal_col}">{kcal}</div><div class="lbl">Kcal</div></div>
    <div class="macro"><div class="val" style="color:{prot_col}">{prot}</div><div class="lbl">Prot</div></div>
    <div class="macro"><div class="val" style="color:{carbo_col}">{carbo}</div><div class="lbl">Carbo</div></div>
    <div class="macro"><div class="val" style="color:{grassi_col}">{grassi}</div><div class="lbl">Grassi</div></div>
  </div>
{pasti_html}
</div>'''

G = '#38a169'; Y = '#d69e2e'

# ── ALTERNATIVE LUNEDÌ ───────────────────────────────────────────────────────
alt_col_1 = alt_item('🟢', 'Pancake + miele + fragole + 2 uova', [
    ('Pancake Piacersi Conad','100g',215,'12.3g','36.0g','5.8g','1.8g',True),
    ('Miele di acacia bio','10g',33,'0.1g','8.3g','0g','0g',True),
    ('Fragole','150g',48,'1.0g','11.6g','0.4g','3.0g',False),
    ('2 uova intere','120g',172,'15.0g','0.8g','11.4g','0g',False),
], prep_cls='verde', prep_t='5 min')

alt_col_2 = alt_item('🟢', 'Yogurt greco + granola + kiwi + 2 uova', [
    ('Yogurt greco 0% Mevgal','150g',90,'16.5g','6.0g','0g','0g',True),
    ('Granola bio Verso Natura','40g',188,'4.4g','22.0g','8.4g','3.2g',True),
    ('Kiwi','150g',92,'1.7g','22.5g','0.8g','4.5g',False),
    ('2 uova intere','120g',172,'15.0g','0.8g','11.4g','0g',False),
], prep_cls='verde', prep_t='5 min')

alt_pra_1 = alt_item('🟡', 'Riso + petto di pollo + contorno misto', [
    ('Riso basmati integrale Scotti','100g',354,'9.1g','72.5g','2.4g','2.5g',True),
    ('Petto di pollo','200g',220,'46.0g','0g','5.0g','0g',False),
    ('Contorno misto Orogel','150g',38,'3.3g','4.5g','0g','3.3g',True),
    ('Olio EVO','10g',90,'0g','0g','10.0g','0g',True),
], prep_cls='giallo', prep_t='20 min')

alt_pra_2 = alt_item('🟢', 'Riso + tonno al naturale + pomodori', [
    ('Riso basmati integrale Scotti','100g',354,'9.1g','72.5g','2.4g','2.5g',True),
    ('Tonno al naturale','120g',120,'28.0g','0g','1.0g','0g',False),
    ('Pomodori','150g',30,'1.5g','6.0g','0.3g','1.5g',False),
    ('Olio EVO','10g',90,'0g','0g','10.0g','0g',True),
], prep_cls='verde', prep_t='5 min')

alt_pra_3 = alt_item('🔴', 'Riso + salmone al forno + zucchine', [
    ('Riso basmati integrale Scotti','100g',354,'9.1g','72.5g','2.4g','2.5g',True),
    ('Salmone','150g',250,'33.0g','0g','12.0g','0g',False),
    ('Zucchine','150g',25,'1.5g','3.5g','0.3g','1.5g',False),
    ('Olio EVO','10g',90,'0g','0g','10.0g','0g',True),
], prep_cls='rosso', prep_t='30 min')

# ── LUNEDÌ ───────────────────────────────────────────────────────────────────
lun_pasti = '\n'.join([
    pasto('🌅','Colazione','verde','5 min','636','38g','70g','22g','7g',
        'Yogurt greco <small>150g</small> · Granola <small>50g</small> · Miele <small>10g</small> · Banana <small>120g</small> · 2 uova <small>120g</small>',
        dettagli=[
            det_item('Yogurt greco 0% Mevgal','150g','90','16.5g','6.0g','0g','0g',is_real=True),
            det_item('Granola bio Verso Natura','50g','234','5.5g','27.5g','10.5g','4.0g',is_real=True),
            det_item('Miele di acacia bio','10g','33','0.1g','8.3g','0g','0g',is_real=True),
            det_item('Banana','120g','107','1.3g','27.6g','0.4g','3.1g',is_real=False),
            det_item('2 uova intere','120g','172','15.0g','0.8g','11.4g','0g',is_real=False),
            det_item('','','636','38.4g','70.2g','22.3g','7.1g',is_total=True),
        ],
        alternative=[alt_col_1, alt_col_2]
    ),
    pasto('🍎','Spuntino mattina','verde','2 min','458','36g','30g','19g','4g',
        'Fiocchi di latte <small>200g</small> · Crackers <small>30g</small> · BBmix Proteico <small>30g</small>',
        dettagli=[
            det_item('Fiocchi di latte 3% Piacersi','200g','166','26.0g','2.0g','4.0g','0g',is_real=True),
            det_item("Crackers fiori d'acqua",'30g','123','3.3g','21.9g','2.1g','1.6g',is_real=True),
            det_item('BBmix Proteico Ventura','30g','170','6.9g','5.7g','12.9g','2.4g',is_real=True),
            det_item('','','459','36.2g','29.6g','19.0g','4.0g',is_total=True),
        ]
    ),
    pasto('🍽️','Pranzo','giallo','15 min','686','57g','77g','16g','5g',
        'Riso basmati <small>100g</small> · Merluzzo <small>250g</small> · Spinaci <small>150g</small> · Olio EVO <small>10g</small>',
        dettagli=[
            det_item('Riso basmati integrale Scotti','100g','354','9.1g','72.5g','2.4g','2.5g',is_real=True),
            det_item('Merluzzo surgelato Conad','250g','190','42.5g','0g','2.2g','0g',is_real=True),
            det_item('Spinaci surgelati bio','150g','52','5.1g','4.3g','1.0g','2.8g',is_real=True),
            det_item('Olio EVO (a crudo)','10g','90','0g','0g','10.0g','0g',is_real=True),
            det_item('','','686','56.7g','76.8g','15.6g','5.3g',is_total=True),
        ],
        alternative=[alt_pra_1, alt_pra_2, alt_pra_3]
    ),
    pasto('⚡','Pre-allenamento (ore 17)','verde','2 min','168','17g','27g','0g','4g',
        'Yogurt greco <small>150g</small> · Mela <small>150g</small>',
        dettagli=[
            det_item('Yogurt greco 0% Mevgal','150g','90','16.5g','6.0g','0g','0g',is_real=True),
            det_item('Mela','150g','78','0.4g','21.0g','0.3g','3.6g',is_real=False),
            det_item('','','168','16.9g','27.0g','0.3g','3.6g',is_total=True),
        ]
    ),
    pasto('🌙','Cena — Post-workout (fisso)','verde','5 min','521','35g','82g','7g','4g',
        'Crema di riso <small>70g</small> · HTP Whey <small>40g</small> · Banana <small>80g</small> · Mandorle <small>10g</small>',
        note='🔁 Pasto fisso post-allenamento',
        dettagli=[
            det_item('Crema di riso Mellin','70g','271','5.4g','60.2g','0.8g','0g',is_real=True),
            det_item('HTP Whey Idrolizzate','40g','161','35.6g','1.2g','1.3g','0.6g',is_real=True),
            det_item('Banana','80g','71','0.9g','18.4g','0.2g','2.1g',is_real=False),
            det_item('Mandorle','10g','58','2.1g','2.2g','5.0g','1.2g',is_real=False),
            det_item('','','561','44.0g','82.0g','7.3g','3.9g',is_total=True),
        ]
    ),
])
panel_lun = day_panel(0,'Lunedì','palestra','🏋️ Allenamento','2470','183g','285g','64g',G,G,G,Y,lun_pasti)

def s(icon,title,prep_cls,prep_t,mk,mp,mc,mg,mf,ali,note=None,alt=None):
    return pasto(icon,title,prep_cls,prep_t,mk,mp,mc,mg,mf,ali,note=note,alternative=alt)

mar_pasti='\n'.join([
    s('🌅','Colazione','verde','5 min','513','37g','58g','15g','8g','Yogurt greco <small>150g</small> · Granola <small>40g</small> · Miele <small>8g</small> · Kiwi <small>150g</small> · 1 uovo + 2 albumi'),
    s('🍎','Spuntino mattina','verde','2 min','289','29g','24g','6g','2g','Fiocchi di latte <small>200g</small> · Crackers <small>30g</small>'),
    s('🍽️','Pranzo','giallo','15 min','580','50g','71g','8g','8g','Riso basmati <small>80g</small> · Minestrone Alce Nero <small>350g</small> · Sgombro <small>125g</small> · Albumi 3'),
    s('🍊','Spuntino pomeriggio','verde','1 min','128','7g','12g','4g','3g','Parmareggio Snack <small>20g</small> · Fragole <small>150g</small>'),
    s('🌙','Cena','giallo','15 min','608','47g','41g','28g','9g','Hamburger vitello <small>150g</small> · Fagiolini <small>200g</small> · Olio EVO <small>10g</small> · Piadina <small>65g</small>'),
])
panel_mar=day_panel(1,'Martedì','riposo','🏃 Riposo + Corsa','2117','171g','207g','62g',G,G,G,Y,mar_pasti)

mer_pasti='\n'.join([
    s('🌅','Colazione','verde','5 min','468','28g','57g','18g','5g','Pancake <small>100g</small> · Miele <small>10g</small> · Fragole <small>150g</small> · 2 uova <small>120g</small>'),
    s('🍎','Spuntino mattina','verde','2 min','289','29g','24g','6g','2g','Fiocchi di latte <small>200g</small> · Crackers <small>30g</small>'),
    s('🍽️','Pranzo','giallo','15 min','748','68g','78g','18g','6g','Riso basmati <small>100g</small> · Pollo <small>200g</small> · Contorno misto <small>150g</small> · Olio EVO <small>10g</small> · 3 albumi'),
    s('⚡','Pre-allenamento (ore 17)','verde','2 min','197','18g','34g','0g','3g','Yogurt greco <small>150g</small> · Banana <small>120g</small>'),
    s('🌙','Cena — Post-workout (fisso)','verde','5 min','521','35g','82g','7g','4g','Crema di riso <small>70g</small> · HTP Whey <small>40g</small> · Banana <small>80g</small> · Mandorle <small>10g</small>',note='🔁 Pasto fisso post-allenamento'),
])
panel_mer=day_panel(2,'Mercoledì','palestra','🏋️ Allenamento','2309','182g','277g','56g',G,G,G,Y,mer_pasti)

gio_pasti='\n'.join([
    s('🌅','Colazione','verde','5 min','480','36g','50g','15g','6g','Yogurt greco <small>150g</small> · Granola <small>40g</small> · Miele <small>8g</small> · Pesca <small>150g</small> · 1 uovo + 2 albumi'),
    s('🍎','Spuntino mattina','verde','2 min','336','33g','8g','17g','2g','Fiocchi di latte <small>200g</small> · BBmix Proteico <small>30g</small>'),
    s('🍽️','Pranzo','giallo','15 min','532','41g','55g','15g','5g','Riso basmati <small>70g</small> · Sgombro <small>125g</small> · Spinaci <small>150g</small> · Olio EVO <small>10g</small>'),
    s('🍊','Spuntino pomeriggio','verde','1 min','158','7g','21g','4g','4g','Parmareggio Snack <small>20g</small> · Mela <small>150g</small>'),
    s('🌙','Cena','giallo','20 min','676','62g','80g','11g','12g','Pollo <small>207g</small> · Vellutata zucca/lenticchie <small>350g</small> · Riso basmati <small>83g</small>'),
])
panel_gio=day_panel(3,'Giovedì','riposo','🔵 Riposo','2181','178g','214g','62g',Y,G,Y,G,gio_pasti)

ven_pasti='\n'.join([
    s('🌅','Colazione','verde','5 min','413','27g','57g','12g','5g','Pancake <small>100g</small> · Miele <small>10g</small> · Fragole <small>150g</small> · 1 uovo + 2 albumi'),
    s('🍎','Spuntino mattina','verde','2 min','330','30g','31g','7g','2g','Fiocchi di latte <small>200g</small> · Crackers <small>40g</small>'),
    s('🍽️','Pranzo','giallo','15 min','497','41g','70g','5g','6g','Riso basmati <small>90g</small> · Contorno misto <small>150g</small> · Sgombro <small>125g</small>'),
    s('🍊','Spuntino pomeriggio','verde','1 min','139','8g','15g','4g','2g','Parmareggio Snack <small>20g</small> · Pesca <small>150g</small>'),
    s('🌙','Cena','giallo','15 min','701','59g','41g','33g','9g','Hamburger vitello <small>200g</small> · Fagiolini <small>200g</small> · Olio EVO <small>10g</small> · Piadina <small>65g</small>'),
])
panel_ven=day_panel(4,'Venerdì','riposo','🏃 Riposo + Corsa','2080','165g','214g','61g',G,Y,Y,G,ven_pasti)

sab_pasti='\n'.join([
    s('⚡','Colazione pre-allenamento (ore 6)','verde','3 min','447','28g','34g','21g','6g','Yogurt greco <small>150g</small> · Granola <small>40g</small> · BBmix Proteico <small>30g</small>'),
    s('🍽️','Pranzo post-workout ~10:30','verde','5 min','561','44g','82g','7g','4g','Crema di riso <small>70g</small> · HTP Whey <small>40g</small> · Banana <small>80g</small> · Mandorle <small>10g</small>',note='🔁 Pasto fisso post-allenamento'),
    s('🍊','Spuntino pomeriggio','verde','1 min','248','7g','27g','13g','6g','BBmix Proteico <small>30g</small> · Mela <small>150g</small>'),
    s('🌙','Cena — Piadine 🍕','verde','0 min','~1405','~64g','~111g','~33g','~6g','',note="📦 Piadina integrale: crudo + stracchino + rucola<br>📦 Crescione: pomodoro + mozzarella · 🍺 Du Demon + Beck's"),
])
panel_sab=day_panel(5,'Sabato','palestra','🏋️ Allenamento','2661','143g','253g','74g',Y,Y,G,Y,sab_pasti)

dom_pasti='\n'.join([
    s('🌅','Colazione','verde','5 min','413','27g','57g','12g','5g','Pancake <small>100g</small> · Miele <small>10g</small> · Fragole <small>150g</small> · 1 uovo + 2 albumi'),
    s('🍎','Spuntino mattina','verde','2 min','336','33g','8g','17g','2g','Fiocchi di latte <small>200g</small> · BBmix Proteico <small>30g</small>'),
    s('🍽️','Pranzo libero','verde','0 min','—','—','—','—','—','',note='🍴 Pranzo libero — privilegia proteine e verdure'),
    s('🍊','Spuntino pomeriggio','verde','2 min','168','17g','27g','0g','4g','Yogurt greco <small>150g</small> · Mela <small>150g</small>'),
    s('🌙','Cena','giallo','25 min','509','28g','53g','16g','25g','Lenticchie <small>70g secche</small> · Vellutata zucca/lenticchie <small>350g</small> · Spinaci <small>150g</small> · Olio EVO <small>10g</small>'),
])
panel_dom=day_panel(6,'Domenica','riposo','🔵 Riposo','2073','155g','216g','62g',Y,Y,Y,G,dom_pasti)

HTML = f'''<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Piano Dieta — Estate</title>
<style>
* {{ box-sizing: border-box; margin: 0; padding: 0 }}
body {{ font-family: 'Segoe UI', sans-serif; background: #f0f4f8; color: #2d3748; padding: 16px; max-width: 480px; margin: 0 auto }}
h1 {{ text-align: center; font-size: 1.3em; color: #1a202c; margin-bottom: 2px }}
.stagione-badge {{ text-align: center; margin-bottom: 18px }}
.stagione-chip {{ display: inline-block; background: linear-gradient(135deg,#f6ad55,#f6e05e); color: #744210; padding: 4px 14px; border-radius: 20px; font-size: .78em; font-weight: 700 }}
.section-title {{ font-size: .75em; font-weight: 700; color: #718096; text-transform: uppercase; letter-spacing: .06em; margin-bottom: 8px }}
.settings-btn {{ position: fixed; top: 14px; right: 14px; width: 38px; height: 38px; border-radius: 50%; background: white; border: none; font-size: 1.2em; cursor: pointer; box-shadow: 0 2px 8px rgba(0,0,0,.15); z-index: 100; display: flex; align-items: center; justify-content: center; transition: transform .3s }}
.settings-btn:hover {{ transform: rotate(30deg) }}
.settings-overlay {{ display: none; position: fixed; inset: 0; background: rgba(0,0,0,.4); z-index: 200 }}
.settings-overlay.open {{ display: block }}
.settings-panel {{ position: fixed; top: 0; right: -100%; width: min(340px,90vw); height: 100%; background: white; z-index: 201; transition: right .3s; overflow-y: auto; padding: 20px }}
.settings-panel.open {{ right: 0 }}
.settings-header {{ display: flex; align-items: center; justify-content: space-between; margin-bottom: 20px }}
.settings-header h2 {{ font-size: 1.1em }}
.settings-close {{ background: none; border: none; font-size: 1.4em; cursor: pointer; color: #718096 }}
.settings-section {{ margin-bottom: 20px }}
.settings-section-title {{ font-size: .75em; font-weight: 700; color: #718096; text-transform: uppercase; letter-spacing: .06em; margin-bottom: 10px }}
.settings-preset-row {{ display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 10px }}
.preset-btn {{ padding: 6px 14px; border-radius: 20px; border: 1.5px solid #e2e8f0; background: white; font-size: .78em; font-weight: 600; color: #4a5568; cursor: pointer; transition: all .2s }}
.preset-btn.active {{ background: #2d3748; color: white; border-color: #2d3748 }}
.settings-grid {{ display: grid; grid-template-columns: repeat(7,1fr); gap: 5px }}
.settings-day-btn {{ display: flex; flex-direction: column; align-items: center; gap: 2px; padding: 8px 2px; border-radius: 10px; border: 2px solid #e2e8f0; background: white; cursor: pointer; font-size: .7em; font-weight: 600; color: #718096; transition: all .2s }}
.settings-day-btn.palestra {{ border-color: #e53e3e; background: linear-gradient(135deg,#fff5f5,#fed7d7); color: #c53030 }}
.settings-day-btn.riposo {{ border-color: #3182ce; background: linear-gradient(135deg,#ebf8ff,#bee3f8); color: #2b6cb0 }}
.settings-target {{ display: flex; gap: 10px; margin-top: 10px }}
.settings-target-box {{ flex: 1; border-radius: 10px; padding: 10px; text-align: center }}
.settings-target-box.red {{ background: #fff5f5; border: 1.5px solid #fc8181 }}
.settings-target-box.blue {{ background: #ebf8ff; border: 1.5px solid #63b3ed }}
.settings-target-num {{ font-size: 1em; font-weight: 700 }}
.settings-target-num.red {{ color: #e53e3e }}
.settings-target-num.blue {{ color: #3182ce }}
.settings-target-lbl {{ font-size: .68em; color: #718096; margin-top: 2px }}
.apply-btn {{ width: 100%; padding: 12px; background: #2d3748; color: white; border: none; border-radius: 10px; font-size: .9em; font-weight: 700; cursor: pointer; margin-top: 10px }}
.apply-btn:hover {{ background: #1a202c }}
.reset-btn {{ width: 100%; padding: 10px; background: white; color: #e53e3e; border: 1.5px solid #fc8181; border-radius: 10px; font-size: .85em; font-weight: 600; cursor: pointer; margin-top: 8px }}
.days-nav {{ display: flex; gap: 6px; flex-wrap: wrap; margin-bottom: 18px; justify-content: center }}
.day-nav-btn {{ padding: 8px 14px; border: none; border-radius: 24px; cursor: pointer; font-size: .82em; font-weight: 600; background: white; color: #4a5568; box-shadow: 0 1px 4px rgba(0,0,0,.1); transition: all .2s; border-left: 3px solid #e2e8f0 }}
.day-nav-btn.palestra {{ border-left-color: #e53e3e }}
.day-nav-btn.riposo {{ border-left-color: #3182ce }}
.day-nav-btn.active.palestra {{ background: linear-gradient(135deg,#e53e3e,#fc8181); color: white }}
.day-nav-btn.active.riposo {{ background: linear-gradient(135deg,#3182ce,#63b3ed); color: white }}
.day-panel {{ display: none }}
.day-panel.active {{ display: block }}
.day-header {{ display: flex; align-items: center; gap: 10px; margin-bottom: 14px }}
.day-header h2 {{ font-size: 1.2em }}
.badge {{ padding: 4px 12px; border-radius: 20px; font-size: .75em; font-weight: 700; color: white }}
.badge.palestra {{ background: #e53e3e }}
.badge.riposo {{ background: #3182ce }}
.macros-bar {{ display: flex; gap: 8px; margin-bottom: 16px }}
.macro {{ flex: 1; background: white; border-radius: 10px; padding: 8px; box-shadow: 0 1px 4px rgba(0,0,0,.08); text-align: center }}
.macro .val {{ font-size: .95em; font-weight: 700 }}
.macro .lbl {{ font-size: .62em; color: #718096; margin-top: 2px }}
.pasto-card {{ background: white; border-radius: 14px; overflow: hidden; box-shadow: 0 2px 8px rgba(0,0,0,.07); margin-bottom: 12px }}
.pasto-header {{ padding: 12px 14px; display: flex; align-items: center; gap: 8px }}
.pasto-icon {{ font-size: 1.3em }}
.pasto-info {{ flex: 1 }}
.pasto-title {{ font-weight: 700; font-size: .9em }}
.prep-badge {{ padding: 3px 9px; border-radius: 10px; font-size: .7em; font-weight: 700; white-space: nowrap }}
.prep-badge.verde {{ background: #c6f6d5; color: #276749 }}
.prep-badge.giallo {{ background: #fefcbf; color: #744210 }}
.prep-badge.rosso {{ background: #fed7d7; color: #9b2c2c }}
.pasto-macro-row {{ display: flex; gap: 4px; padding: 6px 14px; flex-wrap: wrap; border-top: 1px solid #f0f4f8 }}
.pasto-macro-pill {{ background: #f7fafc; border-radius: 6px; padding: 2px 7px; font-size: .65em; border: 1px solid #edf2f7; color: #a0aec0 }}
.pasto-macro-pill span {{ font-weight: 600; color: #718096 }}
.pasto-alimenti {{ padding: 8px 14px; font-size: .88em; color: #2d3748; font-weight: 500; line-height: 1.6 }}
.pasto-alimenti small {{ color: #718096; font-size: .82em; margin-left: 2px; font-weight: 400 }}
.note-box {{ background: #fffbeb; border-left: 3px solid #d69e2e; padding: 8px 14px; font-size: .78em; color: #744210 }}
.dettagli-toggle {{ width: 100%; padding: 7px 14px; background: none; border: none; border-top: 1px solid #e2e8f0; cursor: pointer; font-size: .75em; color: #718096; font-weight: 600; text-align: left; display: flex; align-items: center; gap: 5px }}
.dettagli-toggle:hover {{ background: #f7fafc }}
.dettagli-panel {{ display: none; border-top: 1px solid #f0f4f8 }}
.dettagli-panel.open {{ display: block }}
.det-item {{ padding: 8px 14px; border-bottom: 1px solid #f7fafc }}
.det-item:last-child {{ border-bottom: none }}
.det-item.total {{ background: #f7fafc; border-top: 2px solid #e2e8f0 }}
.det-nome-row {{ display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 4px }}
.det-nome {{ font-size: .82em; font-weight: 600; color: #2d3748 }}
.det-dose {{ font-size: .75em; color: #a0aec0 }}
.det-valori {{ display: flex; gap: 10px }}
.det-val {{ font-size: .75em; white-space: nowrap }}
.det-val .lbl {{ color: #a0aec0; font-weight: 600; margin-right: 2px }}
.det-val .num {{ font-weight: 600; color: #4a5568 }}
.real-data {{ color: #38a169; font-size: .75em; font-weight: 700 }}
.est-data {{ color: #e67e22; font-size: .75em; font-weight: 700 }}
.det-note {{ padding: 6px 14px; font-size: .7em; color: #e67e22; border-top: 1px solid #f7fafc; font-style: italic }}
.alt-toggle {{ width: 100%; padding: 8px 14px; background: #f7fafc; border: none; border-top: 1px solid #e2e8f0; cursor: pointer; font-size: .78em; color: #4a5568; font-weight: 600; text-align: left; display: flex; align-items: center; gap: 6px }}
.alt-panel {{ display: none; border-top: 1px solid #e2e8f0 }}
.alt-panel.open {{ display: block }}
.alt-item {{ padding: 10px 14px; border-bottom: 1px solid #f7fafc; display: flex; align-items: flex-start; gap: 10px; cursor: pointer; transition: background .15s }}
.alt-item:last-child {{ border-bottom: none }}
.alt-item:hover {{ background: #f7fafc }}
.alt-item.selected {{ background: #ebf8ff; border-left: 3px solid #3182ce }}
.alt-item.selected .alt-name {{ color: #2b6cb0 }}
.alt-prep {{ font-size: 1.1em; margin-top: 2px }}
.alt-info {{ flex: 1 }}
.alt-name {{ font-weight: 600; font-size: .82em }}
.alt-chips {{ display: flex; gap: 4px; margin-top: 4px; flex-wrap: wrap }}
.alt-chip {{ background: #f0f4f8; border-radius: 6px; padding: 2px 7px; font-size: .68em; color: #4a5568 }}
.alt-chip span {{ font-weight: 700 }}
.alt-item.selected .alt-chip {{ background: #bee3f8 }}
.ripristina-btn {{ display: none; width: 100%; padding: 6px 14px; background: none; border: none; border-top: 1px solid #e2e8f0; font-size: .72em; color: #e53e3e; cursor: pointer; text-align: center; font-weight: 600 }}
.ripristina-btn.visible {{ display: block }}
.legend-row {{ display: flex; justify-content: center; gap: 16px; font-size: .75em; color: #718096; margin: 16px 0 }}
.bottom-note {{ font-size: .72em; color: #a0aec0; text-align: center; padding-bottom: 20px }}
</style>
</head>
<body>
<button class="settings-btn" onclick="openSettings()">⚙️</button>
<div class="settings-overlay" id="settingsOverlay" onclick="closeSettings()"></div>
<div class="settings-panel" id="settingsPanel">
  <div class="settings-header"><h2>⚙️ Impostazioni</h2><button class="settings-close" onclick="closeSettings()">✕</button></div>
  <div class="settings-section">
    <div class="settings-section-title">La tua settimana</div>
    <div class="settings-preset-row">
      <button class="preset-btn active" id="sp1" onclick="applyPreset('standard')">📅 Standard (Lun/Mer/Ven)</button>
      <button class="preset-btn" id="sp2" onclick="applyPreset('custom')">✏️ Personalizza</button>
    </div>
    <div class="settings-grid">
      <button class="settings-day-btn" onclick="toggleGiornoSettings(0)"><span>Lun</span><span id="si0">🏋️</span></button>
      <button class="settings-day-btn" onclick="toggleGiornoSettings(1)"><span>Mar</span><span id="si1">🏃</span></button>
      <button class="settings-day-btn" onclick="toggleGiornoSettings(2)"><span>Mer</span><span id="si2">🏋️</span></button>
      <button class="settings-day-btn" onclick="toggleGiornoSettings(3)"><span>Gio</span><span id="si3">🔵</span></button>
      <button class="settings-day-btn" onclick="toggleGiornoSettings(4)"><span>Ven</span><span id="si4">🏋️</span></button>
      <button class="settings-day-btn" onclick="toggleGiornoSettings(5)"><span>Sab</span><span id="si5">🔵</span></button>
      <button class="settings-day-btn" onclick="toggleGiornoSettings(6)"><span>Dom</span><span id="si6">🔵</span></button>
    </div>
    <div class="settings-target">
      <div class="settings-target-box red"><div class="settings-target-num red">2.400 kcal</div><div class="settings-target-lbl">🔴 <span id="sNAllen">3</span> giorni allenamento</div></div>
      <div class="settings-target-box blue"><div class="settings-target-num blue">2.000 kcal</div><div class="settings-target-lbl">🔵 <span id="sNRiposo">4</span> giorni riposo</div></div>
    </div>
  </div>
  <button class="apply-btn" onclick="applyAndClose()">✅ Applica e chiudi</button>
  <button class="reset-btn" onclick="resetSettings()">🔄 Ripristina impostazioni predefinite</button>
</div>
<h1>Piano Dieta</h1>
<div class="stagione-badge"><span class="stagione-chip">☀️ Estate — Aprile / Settembre</span></div>
<div class="section-title">Seleziona il giorno</div>
<div class="days-nav">
  <button class="day-nav-btn" id="nb0" onclick="showDay(0,this)">Lun</button>
  <button class="day-nav-btn" id="nb1" onclick="showDay(1,this)">Mar</button>
  <button class="day-nav-btn" id="nb2" onclick="showDay(2,this)">Mer</button>
  <button class="day-nav-btn" id="nb3" onclick="showDay(3,this)">Gio</button>
  <button class="day-nav-btn" id="nb4" onclick="showDay(4,this)">Ven</button>
  <button class="day-nav-btn" id="nb5" onclick="showDay(5,this)">Sab</button>
  <button class="day-nav-btn" id="nb6" onclick="showDay(6,this)">Dom</button>
</div>
{panel_lun}
{panel_mar}
{panel_mer}
{panel_gio}
{panel_ven}
{panel_sab}
{panel_dom}
<div class="legend-row"><span>🟢 &lt;5 min</span><span>🟡 10-20 min</span><span>🔴 30+ min</span></div>
<p class="bottom-note">☀️ Piano Estate · POC — Dettagli completi solo sul lunedì</p>
<script>
const DEFAULT=new Set([0,2,4]),corse=new Set([1,4]);
function loadSettings(){{try{{const s=localStorage.getItem('dieta_p');if(s)return new Set(JSON.parse(s));}}catch(e){{}}return new Set(DEFAULT);}}
function saveSettings(){{try{{localStorage.setItem('dieta_p',JSON.stringify([...palestraSet]));}}catch(e){{}}}}
let palestraSet=loadSettings(),tempSet=new Set(palestraSet);
function getType(set,i){{return set.has(i)?'palestra':'riposo';}}
function getIcon(set,i){{return set.has(i)?'🏋️':corse.has(i)?'🏃':'🔵';}}
function getBadge(i){{return palestraSet.has(i)?'🏋️ Allenamento':corse.has(i)?'🏃 Riposo + Corsa':'🔵 Riposo';}}
function updateMain(){{
  document.querySelectorAll('.day-nav-btn').forEach((b,i)=>{{const a=b.classList.contains('active');b.className='day-nav-btn '+getType(palestraSet,i)+(a?' active':'');}});
  for(let i=0;i<7;i++){{const b=document.getElementById('badge-'+i);if(b){{b.className='badge '+getType(palestraSet,i);b.textContent=getBadge(i);}}}}
}}
function updateSettingsPanel(){{
  document.querySelectorAll('.settings-day-btn').forEach((b,i)=>{{b.className='settings-day-btn '+getType(tempSet,i);document.getElementById('si'+i).textContent=getIcon(tempSet,i);}});
  document.getElementById('sNAllen').textContent=tempSet.size;
  document.getElementById('sNRiposo').textContent=7-tempSet.size;
  const isStd=JSON.stringify([...tempSet].sort((a,b)=>a-b))===JSON.stringify([0,2,4]);
  document.getElementById('sp1').classList.toggle('active',isStd);
  document.getElementById('sp2').classList.toggle('active',!isStd);
}}
function showDay(idx,btn){{document.querySelectorAll('.day-panel').forEach(p=>p.classList.remove('active'));document.querySelectorAll('.day-nav-btn').forEach(b=>b.classList.remove('active'));document.getElementById('panel-'+idx).classList.add('active');btn.classList.add('active');}}
function toggleGiornoSettings(idx){{if(tempSet.has(idx))tempSet.delete(idx);else tempSet.add(idx);updateSettingsPanel();}}
function applyPreset(p){{if(p==='standard')tempSet=new Set([0,2,4]);updateSettingsPanel();}}
function openSettings(){{tempSet=new Set(palestraSet);updateSettingsPanel();document.getElementById('settingsOverlay').classList.add('open');document.getElementById('settingsPanel').classList.add('open');}}
function closeSettings(){{tempSet=new Set(palestraSet);document.getElementById('settingsOverlay').classList.remove('open');document.getElementById('settingsPanel').classList.remove('open');}}
function applyAndClose(){{palestraSet=new Set(tempSet);saveSettings();updateMain();document.getElementById('settingsOverlay').classList.remove('open');document.getElementById('settingsPanel').classList.remove('open');const b=document.querySelector('.apply-btn');b.textContent='✅ Salvato!';setTimeout(()=>b.textContent='✅ Applica e chiudi',1500);}}
function resetSettings(){{if(!confirm('Ripristinare le impostazioni predefinite?'))return;try{{localStorage.removeItem('dieta_p');}}catch(e){{}}palestraSet=new Set(DEFAULT);tempSet=new Set(DEFAULT);updateMain();updateSettingsPanel();}}
function toggleDettagli(btn){{const p=btn.nextElementSibling;p.classList.toggle('open');btn.querySelector('.det-arrow').textContent=p.classList.contains('open')?'▲':'▼';btn.querySelector('.det-label').textContent=p.classList.contains('open')?'Nascondi dettagli':'Dettagli alimenti';}}
function toggleAlt(btn){{const p=btn.nextElementSibling;p.classList.toggle('open');btn.querySelector('span:last-child').textContent=p.classList.contains('open')?'▲':'▼';}}

function selectAlt(item) {{
  const panel = item.parentElement;
  const card = panel.closest('.pasto-card');
  const wasSelected = item.classList.contains('selected');
  panel.querySelectorAll('.alt-item').forEach(i => i.classList.remove('selected'));
  if (wasSelected) {{ ripristinaAlt(card.querySelector('.ripristina-btn')); return; }}
  item.classList.add('selected');
  const data = JSON.parse(item.dataset.alt);
  const alimentiEl = card.querySelector('.pasto-alimenti');
  const macroRow = card.querySelector('.pasto-macro-row');
  const detPanel = card.querySelector('.dettagli-panel');
  const prepBadge = card.querySelector('.prep-badge');
  if (!alimentiEl.dataset.original) alimentiEl.dataset.original = alimentiEl.innerHTML;
  if (!macroRow.dataset.original) macroRow.dataset.original = macroRow.innerHTML;
  if (detPanel && !detPanel.dataset.original) detPanel.dataset.original = detPanel.innerHTML;
  if (prepBadge && !prepBadge.dataset.origClass) {{
    prepBadge.dataset.origClass = prepBadge.className;
    prepBadge.dataset.origText = prepBadge.textContent;
  }}
  // Aggiorna prep-badge
  if (prepBadge) {{
    prepBadge.className = 'prep-badge ' + data.prep_cls;
    prepBadge.textContent = '⏱ ' + data.prep_t;
  }}
  // Aggiorna alimenti
  alimentiEl.innerHTML = data.ingredienti.map(i => `${{i.n}} <small>${{i.d}}</small>`).join(' · ');
  // Aggiorna macro pill
  macroRow.innerHTML = `<div class="pasto-macro-pill">K <span>${{data.k}}</span></div><div class="pasto-macro-pill">P <span>${{data.p}}</span></div><div class="pasto-macro-pill">C <span>${{data.c}}</span></div><div class="pasto-macro-pill">G <span>${{data.g}}</span></div><div class="pasto-macro-pill">F <span>${{data.f}}</span></div>`;
  // Aggiorna dettagli
  if (detPanel) {{
    const hasEst = data.ingredienti.some(i => !i.r);
    detPanel.innerHTML = data.ingredienti.map(i => `
      <div class="det-item">
        <div class="det-nome-row"><span class="det-nome"><span class="${{i.r?'real-data':'est-data'}}">${{i.r?'✓':'~'}}</span> ${{i.n}}</span><span class="det-dose">${{i.d}}</span></div>
        <div class="det-valori">
          <span class="det-val"><span class="lbl">K</span><span class="num">${{i.k}}</span></span>
          <span class="det-val"><span class="lbl">P</span><span class="num">${{i.p}}</span></span>
          <span class="det-val"><span class="lbl">C</span><span class="num">${{i.c}}</span></span>
          <span class="det-val"><span class="lbl">G</span><span class="num">${{i.g}}</span></span>
          <span class="det-val"><span class="lbl">F</span><span class="num">${{i.f}}</span></span>
        </div>
      </div>`).join('') +
      `<div class="det-item total"><div class="det-nome-row"><span class="det-nome"><strong>Totale</strong></span></div><div class="det-valori"><span class="det-val"><span class="lbl">K</span><span class="num">${{data.k}}</span></span><span class="det-val"><span class="lbl">P</span><span class="num">${{data.p}}</span></span><span class="det-val"><span class="lbl">C</span><span class="num">${{data.c}}</span></span><span class="det-val"><span class="lbl">G</span><span class="num">${{data.g}}</span></span><span class="det-val"><span class="lbl">F</span><span class="num">${{data.f}}</span></span></div></div>` +
      (hasEst ? '<div class="det-note">~ Valori da fonti standard di riferimento</div>' : '');
  }}
  card.querySelector('.ripristina-btn').classList.add('visible');
}}

function ripristinaAlt(btn) {{
  const card = btn.closest('.pasto-card');
  const alimentiEl = card.querySelector('.pasto-alimenti');
  const macroRow = card.querySelector('.pasto-macro-row');
  const detPanel = card.querySelector('.dettagli-panel');
  const prepBadge = card.querySelector('.prep-badge');
  if (prepBadge && prepBadge.dataset.origClass) {{
    prepBadge.className = prepBadge.dataset.origClass;
    prepBadge.textContent = prepBadge.dataset.origText;
  }}
  if (alimentiEl.dataset.original) alimentiEl.innerHTML = alimentiEl.dataset.original;
  if (macroRow.dataset.original) macroRow.innerHTML = macroRow.dataset.original;
  if (detPanel && detPanel.dataset.original) detPanel.innerHTML = detPanel.dataset.original;
  card.querySelectorAll('.alt-item').forEach(i => i.classList.remove('selected'));
  btn.classList.remove('visible');
}}

updateMain(); updateSettingsPanel();
const map={{0:6,1:0,2:1,3:2,4:3,5:4,6:5}};
const todayIdx=map[new Date().getDay()];
const todayBtn=document.getElementById('nb'+todayIdx);
if(todayBtn)showDay(todayIdx,todayBtn);else showDay(0,document.getElementById('nb0'));
</script>
</body>
</html>'''

with open('/mnt/user-data/outputs/poc_dieta_estate.html','w') as f:
    f.write(HTML)
print(f"✅ File scritto! {len(HTML)} caratteri")
