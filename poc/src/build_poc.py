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

import json as _json, os as _os

def _load_data():
    base = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'data')
    def jload(p): return _json.load(open(p, encoding='utf-8'))
    return {
        'prodotti':    jload(f'{base}/prodotti.json')['prodotti'],
        'articoli':    jload(f'{base}/articoli.json')['articoli'],
        'pasti':       jload(f'{base}/pasti.json')['pasti'],
        'piani':       jload(f'{base}/piani.json')['piani'],
        'categorie':   jload(f'{base}/domini/categorie.json')['categorie'],
        'macro':       jload(f'{base}/domini/macronutrienti.json')['macronutrienti'],
        'stagioni':    jload(f'{base}/domini/stagioni.json')['stagioni'],
        'difficolta':  jload(f'{base}/domini/difficolta.json')['difficolta'],
        'momenti':     jload(f'{base}/domini/momenti_pasto.json')['momenti_pasto'],
    }

def _validate(data):
    try:
        import jsonschema
        base = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'data/schemas')
        def jload(p): return _json.load(open(p, encoding='utf-8'))
        pairs = [('prodotti','prodotto.schema.json'),('articoli','articolo.schema.json'),
                 ('pasti','pasto.schema.json')]
        for key, sf in pairs:
            schema = jload(f'{base}/{sf}')
            for item in data[key]:
                jsonschema.validate(item, schema)
        print("✅ Validazione schema OK")
    except ImportError:
        print("⚠️  jsonschema non installato — pip install jsonschema --break-system-packages")
    except Exception as e:
        print(f"❌ Errore validazione: {e}")

def _gen_stagionale(prodotti, stagioni):
    season_months = {s['nome']: set(s['mesi']) for s in stagioni}
    season_labels = {
        'primavera': '🌸 Primavera (Mar · Mag)',
        'estate':    '☀️ Estate (Giu · Ago)',
        'autunno':   '🍂 Autunno (Set · Nov)',
        'inverno':   '❄️ Inverno (Dic · Feb)',
    }
    result = {}
    for stagione in ['primavera','estate','autunno','inverno']:
        months = season_months[stagione]
        prods = [{'nome':p['nome'],'mesi':p['mesi'],'categoria':p['categoria'],'macro':p['macro']}
                 for p in prodotti if set(p['mesi']) & months]
        result[stagione] = {'label': season_labels[stagione], 'prodotti': prods}
    return result

def _gen_js_constants(data):
    stagionale = _gen_stagionale(data['prodotti'], data['stagioni'])
    cat_info   = {c['nome']: {'icon': c['icona'], 'label': c['label']} for c in data['categorie']}
    macro_info = {m['nome']: {'icon': m['icona'], 'label': m['label']} for m in data['macro']}
    cat_order  = [c['nome'] for c in data['categorie']]
    macro_order= [m['nome'] for m in data['macro']]
    diff_rules = [{'nome':d['nome'],'min':d['tempo_min'],'max':d['tempo_max']} for d in data['difficolta']]
    return (
        f"const STAGIONALE = {_json.dumps(stagionale, ensure_ascii=False)};\n"
        f"const CAT_INFO = {_json.dumps(cat_info, ensure_ascii=False)};\n"
        f"const MACRO_INFO = {_json.dumps(macro_info, ensure_ascii=False)};\n"
        f"const CAT_ORDER = {_json.dumps(cat_order)};\n"
        f"const MACRO_ORDER = {_json.dumps(macro_order)};\n"
        f"const DIFFICOLTA_RULES = {_json.dumps(diff_rules)};\n"
        f"const MESI_ABBR = ['gen','feb','mar','apr','mag','giu','lug','ago','set','ott','nov','dic'];\n"
        f"const MESI_NUM = {{gen:1,feb:2,mar:3,apr:4,mag:5,giu:6,lug:7,ago:8,set:9,ott:10,nov:11,dic:12}};\n"
        f""
    )

_DATA = _load_data()
_validate(_DATA)
_JS_CONSTANTS = _gen_js_constants(_DATA)

HTML = f'''<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Piano Dieta — Estate</title>
<style>
* {{ box-sizing: border-box; margin: 0; padding: 0 }}
body {{ font-family: 'Segoe UI', sans-serif; background: #f0f4f8; color: #2d3748; padding: 16px 16px 80px 16px; max-width: 480px; margin: 0 auto }}
/* BOTTOM NAV */
.bottom-nav {{ position: fixed; bottom: 0; left: 0; right: 0; background: white; border-top: 1px solid #e2e8f0; display: flex; justify-content: space-around; padding: 8px 0 calc(8px + env(safe-area-inset-bottom)); z-index: 100; max-width: 480px; margin: 0 auto }}
.nav-item {{ display: flex; flex-direction: column; align-items: center; gap: 3px; padding: 4px 16px; border: none; background: none; cursor: pointer; color: #a0aec0; transition: color .2s }}
.nav-item.active {{ color: #3182ce }}
.nav-item .nav-icon {{ font-size: 1.3em }}
.nav-item .nav-label {{ font-size: .62em; font-weight: 600 }}
/* PAGINE */
.page {{ display: none }}
.page.active {{ display: block }}
h1 {{ text-align: center; font-size: 1.3em; color: #1a202c; margin-bottom: 2px }}
.stagione-badge {{ text-align: center; margin-bottom: 18px }}
.stagione-chip {{ display: inline-block; background: linear-gradient(135deg,#f6ad55,#f6e05e); color: #744210; padding: 4px 14px; border-radius: 20px; font-size: .78em; font-weight: 700 }}
.section-title {{ font-size: .75em; font-weight: 700; color: #718096; text-transform: uppercase; letter-spacing: .06em; margin-bottom: 8px }}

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
/* MODAL */
.modal-overlay {{ display: none; position: fixed; inset: 0; background: rgba(0,0,0,.5); z-index: 300; align-items: center; justify-content: center; padding: 24px }}
.modal-overlay.open {{ display: flex }}
.modal-box {{ background: white; border-radius: 16px; padding: 24px; width: 100%; max-width: 320px }}
.modal-title {{ font-size: 1em; font-weight: 700; margin-bottom: 10px }}
.modal-msg {{ font-size: .85em; color: #4a5568; line-height: 1.5; margin-bottom: 20px }}
.modal-close {{ position: absolute; top: 16px; right: 16px; background: none; border: none; font-size: 1.3em; color: #a0aec0; cursor: pointer }}
.modal-box {{ position: relative }}
.modal-actions {{ display: flex; justify-content: space-between; gap: 10px }}
.modal-btn {{ flex: 1; padding: 10px; border-radius: 10px; border: none; font-size: .88em; font-weight: 600; cursor: pointer }}
.modal-btn.cancel {{ background: #f0f4f8; color: #4a5568 }}
.modal-btn.confirm {{ background: #e53e3e; color: white }}
/* SALVA BTN in fondo sotto-pagina */
.subpage-save-bar {{ padding: 16px; border-top: 1px solid #e2e8f0; margin-top: 8px }}
/* STAGIONALITÀ */
.stag-search-bar {{ position: relative; margin-bottom: 14px }}
.stag-search-bar input {{ width: 100%; padding: 10px 14px 10px 38px; border-radius: 12px; border: 1.5px solid #e2e8f0; font-size: .88em; background: white; outline: none; transition: border .2s }}
.stag-search-bar input:focus {{ border-color: #3182ce }}
.stag-search-bar .search-icon {{ position: absolute; left: 12px; top: 50%; transform: translateY(-50%); color: #a0aec0; font-size: 1em }}
.stag-search-bar .clear-btn {{ position: absolute; right: 10px; top: 50%; transform: translateY(-50%); background: none; border: none; color: #a0aec0; cursor: pointer; font-size: 1em; display: none }}
.stag-search-bar.has-text .clear-btn {{ display: block }}
.stag-tabs {{ display: flex; gap: 6px; margin-bottom: 16px; overflow-x: auto; padding-bottom: 2px }}
.stag-tab {{ padding: 7px 14px; border: none; border-radius: 20px; cursor: pointer; font-size: .82em; font-weight: 600; background: white; color: #718096; box-shadow: 0 1px 4px rgba(0,0,0,.08); white-space: nowrap; transition: all .2s }}
.stag-tab.active {{ color: white }}
.stag-tab.primavera.active {{ background: linear-gradient(135deg,#68d391,#38a169) }}
.stag-tab.estate.active {{ background: linear-gradient(135deg,#f6ad55,#dd6b20) }}
.stag-tab.autunno.active {{ background: linear-gradient(135deg,#fc8181,#c53030) }}
.stag-tab.inverno.active {{ background: linear-gradient(135deg,#63b3ed,#2b6cb0) }}
.stag-season {{ display: none }}
.stag-season.active {{ display: block }}
.stag-categoria {{ margin-bottom: 16px }}
.stag-cat-header {{ display: flex; align-items: center; gap: 8px; margin-bottom: 10px }}
.stag-cat-icon {{ font-size: 1.1em }}
.stag-cat-title {{ font-size: .78em; font-weight: 700; color: #718096; text-transform: uppercase; letter-spacing: .06em }}
.stag-products {{ display: flex; flex-wrap: wrap; gap: 8px }}
.stag-chip-wrap {{ display: inline-flex }}
.stag-chip {{ border-radius: 20px; padding: 5px 12px 4px; font-size: .82em; font-weight: 500; box-shadow: 0 1px 3px rgba(0,0,0,.06); border: 1.5px solid #e2e8f0; background: white; color: #2d3748; display: flex; flex-direction: column; align-items: center; gap: 1px }}
.stag-chip.in-stagione {{ background: #c6f6d5; border-color: #38a169; color: #276749 }}
.stag-chip.inizio-stagione {{ background: #fefcbf; border-color: #d69e2e; color: #744210 }}
.stag-chip.fine-stagione {{ background: #feebc8; border-color: #dd6b20; color: #7b341e }}
.stag-chip.fuori-stagione {{ background: #f7fafc; border-color: #cbd5e0; color: #a0aec0 }}
.stag-chip.tutto-anno {{ background: #ebf8ff; border-color: #63b3ed; color: #2c5282 }}
.stag-chip-nome {{ font-weight: 500 }}
.stag-chip-mesi {{ font-size: .68em; opacity: .75 }}
.stag-leggenda {{ display: flex; gap: 12px; flex-wrap: wrap; margin-top: 16px; padding: 10px 0 }}
.stag-leg-item {{ display: flex; align-items: center; gap: 5px; font-size: .72em; color: #718096 }}
.stag-leg-dot {{ width: 10px; height: 10px; border-radius: 50%; flex-shrink: 0 }}
.stag-nota {{ font-size: .7em; color: #a0aec0; text-align: center; margin-top: 8px; font-style: italic }}
/* SECONDARY TABS */
.sec-tabs {{ display: flex; border-bottom: 2px solid #e2e8f0; margin-bottom: 16px }}
.sec-tab {{ flex: 1; padding: 10px 6px; text-align: center; border: none; background: none; font-size: .82em; font-weight: 600; color: #a0aec0; cursor: pointer; border-bottom: 2px solid transparent; margin-bottom: -2px; transition: all .2s }}
.sec-tab.active {{ color: #3182ce; border-bottom-color: #3182ce }}
.sec-content {{ display: none }}
.sec-content.active {{ display: block }}
/* FILTRI DROPDOWN */
.filt-row {{ display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 10px; position: relative; z-index: 10 }}
.filt-wrap {{ position: relative }}
.filt-btn {{ display: flex; align-items: center; gap: 6px; padding: 7px 12px; border-radius: 20px; border: 1.5px solid #e2e8f0; background: white; font-size: .78em; font-weight: 600; color: #718096; cursor: pointer; white-space: nowrap }}
.filt-btn.active {{ border-color: #3182ce; background: #ebf8ff; color: #2b6cb0 }}
.filt-count {{ background: #3182ce; color: white; border-radius: 10px; padding: 1px 6px; font-size: .72em; display: none }}
.filt-count.visible {{ display: inline }}
.filt-panel {{ display: none; position: absolute; top: calc(100% + 6px); left: 0; width: 210px; background: white; border-radius: 12px; border: 1px solid #e2e8f0; box-shadow: 0 4px 16px rgba(0,0,0,.12); z-index: 50; overflow: hidden }}
.filt-panel.open {{ display: block }}
.filt-panel-right {{ left: auto; right: 0; width: 180px }}
.filt-search-wrap {{ padding: 8px 10px; border-bottom: 1px solid #f0f4f8 }}
.filt-search-wrap input {{ width: 100%; border: 1px solid #e2e8f0; border-radius: 8px; padding: 5px 10px; font-size: .78em; outline: none; box-sizing: border-box }}
.filt-opts {{ max-height: 200px; overflow-y: auto }}
.filt-opts label {{ display: flex; align-items: center; gap: 10px; padding: 9px 12px; font-size: .82em; cursor: pointer; border-bottom: 1px solid #f7fafc }}
.filt-opts label:last-child {{ border-bottom: none }}
.filt-opts label:hover {{ background: #f7fafc }}
.filt-opts label.rag-selected {{ background: #ebf8ff; color: #2b6cb0; font-weight: 600 }}
.filt-footer {{ padding: 8px 12px; border-top: 1px solid #f0f4f8; display: flex; justify-content: space-between }}
.filt-footer button {{ font-size: .72em; border: none; background: none; cursor: pointer }}
.filt-footer button:first-child {{ color: #718096 }}
.filt-footer button:last-child {{ color: #3182ce; font-weight: 600 }}
.filt-toggle-wrap {{ display: flex; align-items: center; gap: 6px; padding: 7px 12px; border-radius: 20px; border: 1.5px solid #e2e8f0; background: white; font-size: .78em; font-weight: 600; color: #718096 }}
.filt-mid-row {{ display: flex; align-items: center; justify-content: space-between; margin-bottom: 12px }}
.prod-count {{ font-size: .72em; color: #a0aec0 }}
/* CHIP CLICCABILE */
.stag-chip-wrap {{ cursor: pointer }}
.stag-chip-wrap:active .stag-chip {{ opacity: .7 }}
/* PRODOTTI SOTTO-MENU */
.prodotti-menu {{ display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin-top: 16px }}
.prodotti-card {{ background: white; border-radius: 14px; padding: 20px 16px; box-shadow: 0 2px 8px rgba(0,0,0,.07); cursor: pointer; text-align: center; transition: transform .15s }}
.prodotti-card:hover {{ transform: translateY(-2px) }}
.prodotti-card .pc-icon {{ font-size: 2em; margin-bottom: 8px }}
.prodotti-card .pc-label {{ font-size: .85em; font-weight: 700; color: #2d3748 }}
.prodotti-card .pc-desc {{ font-size: .72em; color: #718096; margin-top: 3px }}
.prodotti-card.soon {{ opacity: .5; cursor: default }}
.prodotti-card.soon:hover {{ transform: none }}
/* ARTICOLI LISTA */
.art-filtri {{ display: flex; gap: 6px; margin-bottom: 12px; flex-wrap: wrap }}
.art-filtro {{ padding: 5px 12px; border-radius: 20px; border: 1.5px solid #e2e8f0; background: white; font-size: .75em; font-weight: 600; color: #718096; cursor: pointer }}
.art-filtro.active {{ background: #2d3748; color: white; border-color: #2d3748 }}
.art-table {{ width: 100%; border-collapse: collapse; font-size: .82em }}
.art-table th {{ text-align: left; color: #a0aec0; font-weight: 600; padding: 8px 10px; border-bottom: 2px solid #e2e8f0; font-size: .75em }}
.art-table td {{ padding: 9px 10px; border-bottom: 1px solid #f7fafc; vertical-align: middle }}
.art-table tr:last-child td {{ border-bottom: none }}
.art-code {{ font-family: monospace; font-size: .78em; color: #718096; font-weight: 600 }}
.art-nome {{ font-weight: 500; color: #2d3748 }}
.art-badge {{ display: inline-block; padding: 2px 8px; border-radius: 10px; font-size: .68em; font-weight: 700 }}
.art-badge.comprato {{ background: #ebf8ff; color: #2b6cb0 }}
.art-badge.homemade {{ background: #f0fff4; color: #276749 }}
.art-badge.discontinued {{ background: #fff5f5; color: #c53030 }}
/* PROGRESSIONE / PERFORMANCE / TARGET */
.placeholder-page {{ text-align: center; padding: 50px 20px }}
.placeholder-icon {{ font-size: 3em; margin-bottom: 16px }}
.placeholder-title {{ font-size: 1.1em; font-weight: 700; margin-bottom: 8px }}
.placeholder-desc {{ font-size: .85em; color: #718096; line-height: 1.6 }}
.target-row {{ padding: 14px 16px; border-bottom: 1px solid #f7fafc }}
.target-row:last-child {{ border-bottom: none }}
.target-label {{ font-size: .82em; font-weight: 600; color: #2d3748; margin-bottom: 6px }}
.target-values {{ display: flex; gap: 12px; align-items: center }}
.target-val {{ text-align: center }}
.target-val .tv-num {{ font-size: 1em; font-weight: 700 }}
.target-val .tv-lbl {{ font-size: .65em; color: #a0aec0; margin-top: 1px }}
.target-val.current .tv-num {{ color: #3182ce }}
.target-val.new .tv-num {{ color: #38a169 }}
.target-arrow {{ color: #cbd5e0; font-size: 1.2em }}
/* RISULTATI RICERCA */
.search-results {{ display: none }}
.search-results.active {{ display: block }}
.search-group {{ margin-bottom: 16px }}
.search-group-title {{ font-size: .8em; font-weight: 700; color: #4a5568; margin-bottom: 8px; display: flex; align-items: center; gap: 6px }}
.no-results {{ text-align: center; color: #a0aec0; font-size: .88em; padding: 40px 0 }}
/* SOTTO-PAGINE */
.subpage {{ display: none }}
.subpage.active {{ display: block }}
.subpage-header {{ display: flex; align-items: center; gap: 10px; margin-bottom: 20px }}
.back-btn {{ background: none; border: none; font-size: 1.4em; cursor: pointer; color: #3182ce; padding: 0; line-height: 1 }}
.subpage-header h2 {{ font-size: 1.1em; font-weight: 700 }}
/* LISTA VOCI UTENTE */
.utente-section {{ background: white; border-radius: 14px; overflow: hidden; box-shadow: 0 2px 8px rgba(0,0,0,.07); margin-bottom: 12px }}
.utente-section-title {{ font-size: .72em; font-weight: 700; color: #718096; text-transform: uppercase; letter-spacing: .06em; padding: 12px 16px 4px }}
.utente-row {{ display: flex; align-items: center; justify-content: space-between; padding: 13px 16px; border-bottom: 1px solid #f0f4f8; cursor: pointer }}
.utente-row:last-child {{ border-bottom: none }}
.utente-row:hover {{ background: #f7fafc }}
.utente-row .row-left {{ display: flex; align-items: center; gap: 10px }}
.utente-row .row-icon {{ font-size: 1.1em }}
.utente-row .row-label {{ font-size: .88em; font-weight: 500 }}
.utente-row .row-arrow {{ color: #cbd5e0; font-size: .9em }}
.utente-row .row-value {{ font-size: .82em; color: #718096 }}
/* PROFILO CARD */
.profilo-card {{ background: white; border-radius: 14px; padding: 16px; box-shadow: 0 2px 8px rgba(0,0,0,.07); margin-bottom: 12px; display: flex; align-items: center; gap: 14px }}
.profilo-avatar {{ width: 52px; height: 52px; border-radius: 50%; background: linear-gradient(135deg,#3182ce,#63b3ed); display: flex; align-items: center; justify-content: center; font-size: 1.5em; color: white; flex-shrink: 0 }}
.profilo-info .name {{ font-size: 1.05em; font-weight: 700 }}
.profilo-info .sub {{ font-size: .78em; color: #718096; margin-top: 2px }}
/* TOGGLE SWITCH */
.toggle-row {{ display: flex; align-items: center; justify-content: space-between; padding: 13px 16px; border-bottom: 1px solid #f0f4f8 }}
.toggle-row:last-child {{ border-bottom: none }}
.toggle-left {{ flex: 1 }}
.toggle-label {{ font-size: .88em; font-weight: 500 }}
.toggle-desc {{ font-size: .72em; color: #718096; margin-top: 2px }}
.toggle-switch {{ position: relative; width: 44px; height: 26px; flex-shrink: 0 }}
.toggle-switch input {{ opacity: 0; width: 0; height: 0 }}
.toggle-slider {{ position: absolute; inset: 0; background: #cbd5e0; border-radius: 26px; cursor: pointer; transition: .2s }}
.toggle-slider:before {{ content: ''; position: absolute; width: 20px; height: 20px; left: 3px; top: 3px; background: white; border-radius: 50%; transition: .2s }}
input:checked + .toggle-slider {{ background: #3182ce }}
input:checked + .toggle-slider:before {{ transform: translateX(18px) }}
</style>
</head>
<body>


<!-- PAGINA PIANO -->
<div class="page active" id="page-piano">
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
</div><!-- /page-piano -->

<!-- PAGINA PRODOTTI -->
<div class="page" id="page-prodotti">

  <!-- MAIN con tab secondarie -->
  <div id="prodotti-main">
    <h1>Prodotti</h1>
    <div class="sec-tabs">
      <button class="sec-tab active" id="ptab-prodotti" onclick="showSecTab('prodotti',this)">Prodotti</button>
      <button class="sec-tab" id="ptab-articoli" onclick="showSecTab('articoli',this)">Articoli</button>
      <button class="sec-tab" id="ptab-pasti" onclick="showSecTab('pasti',this)">Pasti</button>
    </div>

    <!-- TAB: PRODOTTI -->
    <div class="sec-content active" id="seccontent-prodotti">
      <div class="stag-search-bar" id="stagSearchBar">
        <span class="search-icon">🔍</span>
        <input type="text" id="stagSearch" placeholder="Cerca un prodotto..." oninput="prodFiltra(this.value)">
        <button class="clear-btn" onclick="prodClear()">✕</button>
      </div>
      <!-- FILTRI ROW -->
      <div class="filt-row">
        <div class="filt-wrap" id="fw-categoria">
          <button class="filt-btn" id="fb-categoria" onclick="toggleDropdown(\'categoria\')">
            Categoria <span class="filt-count" id="fc-categoria"></span> ▾
          </button>
          <div class="filt-panel" id="fp-categoria">
            <div class="filt-search-wrap"><input type="text" placeholder="Cerca categoria..." oninput="filterOpts(\'categoria\',this.value)"></div>
            <div class="filt-opts" id="fo-categoria">
              <label><input type="checkbox" value="frutta" onchange="updateCount(\'categoria\')"> 🍎 Frutta</label>
              <label><input type="checkbox" value="frutta_secca" onchange="updateCount(\'categoria\')"> 🥜 Frutta secca</label>
              <label><input type="checkbox" value="verdura" onchange="updateCount(\'categoria\')"> 🥦 Verdura</label>
              <label><input type="checkbox" value="pesce" onchange="updateCount(\'categoria\')"> 🐟 Pesce</label>
              <label><input type="checkbox" value="cereali" onchange="updateCount(\'categoria\')"> 🌾 Cereali e tuberi</label>
              <label><input type="checkbox" value="prodotti_da_forno" onchange="updateCount(\'categoria\')"> 🍞 Prodotti da forno</label>
            </div>
            <div class="filt-footer">
              <button onclick="deselectAll(\'categoria\')">Deseleziona tutto</button>
            </div>
          </div>
        </div>
        <div class="filt-wrap" id="fw-macro">
          <button class="filt-btn" id="fb-macro" onclick="toggleDropdown(\'macro\')">
            Macro <span class="filt-count" id="fc-macro"></span> ▾
          </button>
          <div class="filt-panel" id="fp-macro">
            <div class="filt-opts" id="fo-macro">
              <label><input type="checkbox" value="proteine" onchange="updateCount(\'macro\')"> 💪 Proteine</label>
              <label><input type="checkbox" value="carboidrati" onchange="updateCount(\'macro\')"> 🌾 Carboidrati</label>
              <label><input type="checkbox" value="grassi" onchange="updateCount(\'macro\')"> 🥑 Grassi</label>
              <label><input type="checkbox" value="fibre" onchange="updateCount(\'macro\')"> 🥬 Fibre</label>
            </div>
            <div class="filt-footer">
              <button onclick="deselectAll(\'macro\')">Deseleziona tutto</button>
            </div>
          </div>
        </div>
        <div class="filt-wrap" id="fw-stagione">
          <button class="filt-btn" id="fb-stagione" onclick="toggleDropdown(\'stagione\')">
            Stagione <span class="filt-count" id="fc-stagione"></span> ▾
          </button>
          <div class="filt-panel" id="fp-stagione">
            <div class="filt-opts" id="fo-stagione">
              <label><input type="checkbox" value="primavera" onchange="updateCount(\'stagione\')"> 🌸 Primavera</label>
              <label><input type="checkbox" value="estate" onchange="updateCount(\'stagione\')"> ☀️ Estate</label>
              <label><input type="checkbox" value="autunno" onchange="updateCount(\'stagione\')"> 🍂 Autunno</label>
              <label><input type="checkbox" value="inverno" onchange="updateCount(\'stagione\')"> ❄️ Inverno</label>
            </div>
            <div class="filt-footer">
              <button onclick="deselectAll(\'stagione\')">Deseleziona tutto</button>
            </div>
          </div>
        </div>
        <div class="filt-toggle-wrap">
          🗓 Ora
          <label class="toggle-switch">
            <input type="checkbox" id="filtroNow" onchange="aggiornaVistaProdotti()">
            <span class="toggle-slider"></span>
          </label>
        </div>
      </div>
      <div class="filt-mid-row">
        <div style="display:flex;align-items:center;gap:10px">
          <span class="prod-count" id="prod-count"></span>
          <button id="reset-filtri-btn" onclick="resetFiltri()" style="display:none;font-size:.72em;color:#e53e3e;background:none;border:none;cursor:pointer;font-weight:600;padding:0">✕ Reset filtri</button>
        </div>
        <div class="filt-wrap" id="fw-raggrupp">
          <button class="filt-btn" id="fb-raggrupp" onclick="toggleDropdown(\'raggrupp\')">
            Raggruppa: <strong id="raggrupp-label">Categoria</strong> ▾
          </button>
          <div class="filt-panel filt-panel-right" id="fp-raggrupp">
            <div class="filt-opts" id="fo-raggrupp">
              <label class="rag-selected" data-val="categoria" onclick="selectRaggrupp(\'categoria\')">🏷️ Per categoria</label>
              <label data-val="macro" onclick="selectRaggrupp(\'macro\')">💪 Per macro</label>
              <label data-val="nessuno" onclick="selectRaggrupp(\'nessuno\')">📋 Nessuno</label>
            </div>
          </div>
        </div>
      </div>
            <div id="prod-grid"></div>
      <div class="search-results" id="prod-search-results"></div>
      <p class="stag-nota">~ Dati da fonti standard italiane di stagionalità</p>
    </div>

    <!-- TAB: ARTICOLI -->
    <div class="sec-content" id="seccontent-articoli">
      <div class="art-filtri">
        <button class="art-filtro active" onclick="artFiltra('tutti',this)">Tutti</button>
        <button class="art-filtro" onclick="artFiltra('comprato',this)">✓ Comprati</button>
        <button class="art-filtro" onclick="artFiltra('homemade',this)">🏠 Home made</button>
      </div>
      <div style="background:white;border-radius:14px;overflow:hidden;box-shadow:0 2px 8px rgba(0,0,0,.07)">
        <table class="art-table" id="art-table">
          <tr><th>Cod.</th><th>Articolo</th><th>Tipo</th></tr>
          <tr data-tipo="comprato"><td class="art-code">ART001</td><td class="art-nome">Yogurt greco 0% Mevgal</td><td><span class="art-badge comprato">✓ Comprato</span></td></tr>
          <tr data-tipo="comprato"><td class="art-code">ART002</td><td class="art-nome">Granola bio Verso Natura Conad</td><td><span class="art-badge comprato">✓ Comprato</span></td></tr>
          <tr data-tipo="comprato"><td class="art-code">ART003</td><td class="art-nome">Miele di acacia bio Conad</td><td><span class="art-badge comprato">✓ Comprato</span></td></tr>
          <tr data-tipo="comprato"><td class="art-code">ART004</td><td class="art-nome">Banana</td><td><span class="art-badge comprato">✓ Comprato</span></td></tr>
          <tr data-tipo="comprato"><td class="art-code">ART005</td><td class="art-nome">Uova intere</td><td><span class="art-badge comprato">✓ Comprato</span></td></tr>
          <tr data-tipo="comprato"><td class="art-code">ART006</td><td class="art-nome">Albumi d'uovo</td><td><span class="art-badge comprato">✓ Comprato</span></td></tr>
          <tr data-tipo="comprato"><td class="art-code">ART007</td><td class="art-nome">Fiocchi di latte 3% Piacersi</td><td><span class="art-badge comprato">✓ Comprato</span></td></tr>
          <tr data-tipo="comprato"><td class="art-code">ART008</td><td class="art-nome">Crackers fiori d'acqua</td><td><span class="art-badge comprato">✓ Comprato</span></td></tr>
          <tr data-tipo="comprato"><td class="art-code">ART009</td><td class="art-nome">BBmix Proteico Ventura</td><td><span class="art-badge comprato">✓ Comprato</span></td></tr>
          <tr data-tipo="comprato"><td class="art-code">ART010</td><td class="art-nome">Riso basmati integrale Scotti</td><td><span class="art-badge comprato">✓ Comprato</span></td></tr>
          <tr data-tipo="comprato"><td class="art-code">ART011</td><td class="art-nome">Merluzzo surgelato Conad</td><td><span class="art-badge comprato">✓ Comprato</span></td></tr>
          <tr data-tipo="comprato"><td class="art-code">ART012</td><td class="art-nome">Spinaci surgelati bio Verso Natura</td><td><span class="art-badge comprato">✓ Comprato</span></td></tr>
          <tr data-tipo="comprato"><td class="art-code">ART013</td><td class="art-nome">Olio EVO</td><td><span class="art-badge comprato">✓ Comprato</span></td></tr>
          <tr data-tipo="comprato"><td class="art-code">ART014</td><td class="art-nome">Mela</td><td><span class="art-badge comprato">✓ Comprato</span></td></tr>
          <tr data-tipo="comprato"><td class="art-code">ART015</td><td class="art-nome">Crema di riso Mellin</td><td><span class="art-badge comprato">✓ Comprato</span></td></tr>
          <tr data-tipo="comprato"><td class="art-code">ART016</td><td class="art-nome">HTP Whey Idrolizzate</td><td><span class="art-badge comprato">✓ Comprato</span></td></tr>
          <tr data-tipo="comprato"><td class="art-code">ART017</td><td class="art-nome">Mandorle</td><td><span class="art-badge comprato">✓ Comprato</span></td></tr>
          <tr data-tipo="comprato"><td class="art-code">ART018</td><td class="art-nome">Kiwi</td><td><span class="art-badge comprato">✓ Comprato</span></td></tr>
          <tr data-tipo="comprato"><td class="art-code">ART019</td><td class="art-nome">Minestrone Alce Nero</td><td><span class="art-badge comprato">✓ Comprato</span></td></tr>
          <tr data-tipo="comprato"><td class="art-code">ART020</td><td class="art-nome">Sgombro al naturale Delicius</td><td><span class="art-badge comprato">✓ Comprato</span></td></tr>
          <tr data-tipo="comprato"><td class="art-code">ART021</td><td class="art-nome">Fragole</td><td><span class="art-badge comprato">✓ Comprato</span></td></tr>
          <tr data-tipo="comprato"><td class="art-code">ART022</td><td class="art-nome">Parmareggio Snack</td><td><span class="art-badge comprato">✓ Comprato</span></td></tr>
          <tr data-tipo="comprato"><td class="art-code">ART023</td><td class="art-nome">Hamburger di vitello</td><td><span class="art-badge comprato">✓ Comprato</span></td></tr>
          <tr data-tipo="comprato"><td class="art-code">ART024</td><td class="art-nome">Fagiolini primavera Findus</td><td><span class="art-badge comprato">✓ Comprato</span></td></tr>
          <tr data-tipo="comprato"><td class="art-code">ART025</td><td class="art-nome">Piadina fresca a spicchi Conad</td><td><span class="art-badge comprato">✓ Comprato</span></td></tr>
          <tr data-tipo="comprato"><td class="art-code">ART026</td><td class="art-nome">Petto di pollo</td><td><span class="art-badge comprato">✓ Comprato</span></td></tr>
          <tr data-tipo="comprato"><td class="art-code">ART027</td><td class="art-nome">Contorno misto Orogel</td><td><span class="art-badge comprato">✓ Comprato</span></td></tr>
          <tr data-tipo="comprato"><td class="art-code">ART028</td><td class="art-nome">Pesca</td><td><span class="art-badge comprato">✓ Comprato</span></td></tr>
          <tr data-tipo="comprato"><td class="art-code">ART029</td><td class="art-nome">Vellutata zucca/lenticchie Piacersi</td><td><span class="art-badge comprato">✓ Comprato</span></td></tr>
          <tr data-tipo="comprato"><td class="art-code">ART030</td><td class="art-nome">Lenticchie Bio Conad</td><td><span class="art-badge comprato">✓ Comprato</span></td></tr>
          <tr data-tipo="comprato"><td class="art-code">ART031</td><td class="art-nome">Ceci secchi</td><td><span class="art-badge comprato">✓ Comprato</span></td></tr>
          <tr data-tipo="comprato"><td class="art-code">ART032</td><td class="art-nome">Pancake Piacersi Conad</td><td><span class="art-badge discontinued">✗ Discontinued</span></td></tr>
          <tr data-tipo="homemade"><td class="art-code">ART033</td><td class="art-nome">Pancake homemade</td><td><span class="art-badge homemade">🏠 Home made</span></td></tr>
        </table>
      </div>
    </div>

    <!-- TAB: PASTI -->
    <div class="sec-content" id="seccontent-pasti">
      <div class="placeholder-page">
        <div class="placeholder-icon">🍽️</div>
        <div class="placeholder-title">Lista Pasti</div>
        <div class="placeholder-desc">Qui verranno elencati i pasti con codice PAS001+,<br>composti dagli articoli del piano.</div>
      </div>
    </div>
  </div>

  <!-- DETTAGLIO PRODOTTO -->
  <div class="subpage" id="prod-detail">
    <div class="subpage-header">
      <button class="back-btn" onclick="hideProdDetail()">‹</button>
      <h2 id="prod-detail-nome"></h2>
    </div>
    <div id="prod-detail-content"></div>
  </div>

</div>

<!-- PAGINA SPESA -->
<div class="page" id="page-spesa">
  <h1>Lista Spesa</h1>
  <div class="stagione-badge"><span class="stagione-chip">🛒 In arrivo</span></div>
  <p style="text-align:center;color:#718096;margin-top:40px;font-size:.9em">Sezione in sviluppo</p>
</div>

<!-- PAGINA UTENTE -->
<div class="page" id="page-utente">
  <div id="utente-main">
    <h1>Utente</h1>
    <div class="profilo-card" style="margin-top:16px">
      <div class="profilo-avatar">👤</div>
      <div class="profilo-info">
        <div class="name">Luca Gigliotti</div>
        <div class="sub">39 anni · 1.74 m · ~83 kg</div>
        <div class="sub">Obiettivo: ricomposizione corporea</div>
      </div>
    </div>
    <div class="utente-section">
      <div class="utente-section-title">Preferenze</div>
      <div class="utente-row" onclick="showSubpage('subpage-piano')">
        <div class="row-left"><span class="row-icon">📅</span><span class="row-label">Impostazioni piano</span></div>
        <span class="row-arrow">›</span>
      </div>
    </div>
    <div class="utente-section">
      <div class="utente-section-title">Salute & Performance</div>
      <div class="utente-row" onclick="showSubpage('subpage-progressione')">
        <div class="row-left"><span class="row-icon">📊</span><span class="row-label">Progressione</span></div>
        <span class="row-arrow">›</span>
      </div>
      <div class="utente-row" onclick="showSubpage('subpage-performance')">
        <div class="row-left"><span class="row-icon">💪</span><span class="row-label">Performance</span></div>
        <span class="row-arrow">›</span>
      </div>
      <div class="utente-row" onclick="showSubpage('subpage-target')">
        <div class="row-left"><span class="row-icon">🎯</span><span class="row-label">Target</span></div>
        <span class="row-arrow">›</span>
      </div>
    </div>
    <div class="utente-section">
      <div class="utente-section-title">Informazioni</div>
      <div class="utente-row">
        <div class="row-left"><span class="row-icon">📋</span><span class="row-label">Piano Dieta</span></div>
        <span class="row-value">v1.0 POC</span>
      </div>
    </div>
  </div>

  <!-- SOTTO-PAGINA IMPOSTAZIONI PIANO -->
  <div class="subpage" id="subpage-piano">
    <div class="subpage-header">
      <button class="back-btn" onclick="checkUnsavedAndGoBack()">‹</button>
      <h2>Impostazioni piano</h2>
    </div>
    <div class="utente-section">
      <div class="utente-section-title">Giorni di palestra</div>
      <div style="padding:14px 16px">
        <div class="settings-grid" style="margin-bottom:12px">
          <button class="settings-day-btn" onclick="toggleGiornoSettings(0)"><span>Lun</span><span id="si0">🏋️</span></button>
          <button class="settings-day-btn" onclick="toggleGiornoSettings(1)"><span>Mar</span><span id="si1">🏃</span></button>
          <button class="settings-day-btn" onclick="toggleGiornoSettings(2)"><span>Mer</span><span id="si2">🏋️</span></button>
          <button class="settings-day-btn" onclick="toggleGiornoSettings(3)"><span>Gio</span><span id="si3">🔵</span></button>
          <button class="settings-day-btn" onclick="toggleGiornoSettings(4)"><span>Ven</span><span id="si4">🏋️</span></button>
          <button class="settings-day-btn" onclick="toggleGiornoSettings(5)"><span>Sab</span><span id="si5">🔵</span></button>
          <button class="settings-day-btn" onclick="toggleGiornoSettings(6)"><span>Dom</span><span id="si6">🔵</span></button>
        </div>
        <div class="settings-target">
          <div class="settings-target-box red"><div class="settings-target-num red">2.400 kcal</div><div class="settings-target-lbl">🔴 <span id="sNAllen">3</span> giorni</div></div>
          <div class="settings-target-box blue"><div class="settings-target-num blue">2.000 kcal</div><div class="settings-target-lbl">🔵 <span id="sNRiposo">4</span> giorni</div></div>
        </div>
      </div>
    </div>
    <div class="utente-section">
      <div class="utente-section-title">Visualizzazione</div>
      <div class="toggle-row">
        <div class="toggle-left">
          <div class="toggle-label">Apri sul giorno corrente</div>
          <div class="toggle-desc">All'apertura seleziona automaticamente il giorno di oggi</div>
        </div>
        <label class="toggle-switch">
          <input type="checkbox" id="toggleAutoDay">
          <span class="toggle-slider"></span>
        </label>
      </div>
    </div>
    <div class="subpage-save-bar">
      <button class="apply-btn" onclick="salvaImpostazioni()">✅ Salva</button>
      <button class="reset-btn" style="margin-top:8px" onclick="resetSettings()">🔄 Ripristina predefinite</button>
    </div>
  </div>

  <!-- SOTTO-PAGINA PROGRESSIONE -->
  <div class="subpage" id="subpage-progressione">
    <div class="subpage-header">
      <button class="back-btn" onclick="hideSubpage()">‹</button>
      <h2>Progressione</h2>
    </div>
    <div class="placeholder-page">
      <div class="placeholder-icon">📊</div>
      <div class="placeholder-title">Peso & Composizione Corporea</div>
      <div class="placeholder-desc">Inserimento manuale o import CSV da Withings.<br>Storico peso, massa grassa, massa muscolare.</div>
    </div>
  </div>

  <!-- SOTTO-PAGINA PERFORMANCE -->
  <div class="subpage" id="subpage-performance">
    <div class="subpage-header">
      <button class="back-btn" onclick="hideSubpage()">‹</button>
      <h2>Performance</h2>
    </div>
    <div class="placeholder-page">
      <div class="placeholder-icon">💪</div>
      <div class="placeholder-title">Dati Allenamento</div>
      <div class="placeholder-desc">Inserimento manuale o import da Hevy.<br>Progressione carichi, serie, ripetizioni.</div>
    </div>
  </div>

  <!-- SOTTO-PAGINA TARGET -->
  <div class="subpage" id="subpage-target">
    <div class="subpage-header">
      <button class="back-btn" onclick="hideSubpage()">‹</button>
      <h2>Target</h2>
    </div>
    <div class="utente-section" style="margin-top:0">
      <div class="utente-section-title">Target in uso nel piano</div>
      <div class="target-row">
        <div class="target-label">🔴 Giorni allenamento</div>
        <div class="target-values">
          <div class="target-val current"><div class="tv-num">2.400</div><div class="tv-lbl">Kcal attuale</div></div>
          <div class="target-arrow">→</div>
          <div class="target-val new"><div class="tv-num">—</div><div class="tv-lbl">Kcal ricalcolato</div></div>
        </div>
      </div>
      <div class="target-row">
        <div class="target-label">🔵 Giorni riposo</div>
        <div class="target-values">
          <div class="target-val current"><div class="tv-num">2.000</div><div class="tv-lbl">Kcal attuale</div></div>
          <div class="target-arrow">→</div>
          <div class="target-val new"><div class="tv-num">—</div><div class="tv-lbl">Kcal ricalcolato</div></div>
        </div>
      </div>
    </div>
    <div class="placeholder-page" style="padding:24px 20px">
      <div class="placeholder-desc">I target ricalcolati appariranno qui quando aggiornerai i dati in Progressione e Performance.</div>
    </div>
    <div class="subpage-save-bar">
      <button class="apply-btn" style="opacity:.4;cursor:default">Applica nuovi target</button>
    </div>
  </div>

</div>

<!-- MODAL MODIFICHE NON SALVATE -->
<div class="modal-overlay" id="unsavedModal">
  <div class="modal-box">
    <button class="modal-close" onclick="closeModal()">✕</button>
    <div class="modal-title">Modifiche non salvate</div>
    <div class="modal-msg">Hai delle modifiche non salvate. Uscendo verranno perse. Vuoi procedere?</div>
    <div class="modal-actions">
      <button class="modal-btn cancel" onclick="closeModal()">Annulla</button>
      <button class="modal-btn confirm" onclick="confirmLeave()">Procedi</button>
    </div>
  </div>
</div>

<!-- BOTTOM NAV -->
<nav class="bottom-nav">
  <button class="nav-item active" id="nav-piano" onclick="showPage('piano',this)">
    <span class="nav-icon">📅</span><span class="nav-label">Piano</span>
  </button>
  <button class="nav-item" id="nav-prodotti" onclick="showPage('prodotti',this)">
    <span class="nav-icon">🗂️</span><span class="nav-label">Prodotti</span>
  </button>
  <button class="nav-item" id="nav-spesa" onclick="showPage('spesa',this)">
    <span class="nav-icon">🛒</span><span class="nav-label">Spesa</span>
  </button>
  <button class="nav-item" id="nav-utente" onclick="showPage('utente',this)">
    <span class="nav-icon">👤</span><span class="nav-label">Utente</span>
  </button>
</nav>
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
  const nAllen = document.getElementById('sNAllen');
  const nRiposo = document.getElementById('sNRiposo');
  if(nAllen) nAllen.textContent=tempSet.size;
  if(nRiposo) nRiposo.textContent=7-tempSet.size;
}}
function showDay(idx,btn){{document.querySelectorAll('.day-panel').forEach(p=>p.classList.remove('active'));document.querySelectorAll('.day-nav-btn').forEach(b=>b.classList.remove('active'));document.getElementById('panel-'+idx).classList.add('active');btn.classList.add('active');}}
function toggleGiornoSettings(idx){{if(tempSet.has(idx))tempSet.delete(idx);else tempSet.add(idx);updateSettingsPanel();updateMain();markUnsaved();}}
function applyPreset(p){{if(p==='standard')tempSet=new Set([0,2,4]);updateSettingsPanel();updateMain();}}
let hasUnsaved = false;
let pendingNavAction = null;

function markUnsaved() {{ hasUnsaved = true; }}
function clearUnsaved() {{ hasUnsaved = false; }}

function salvaImpostazioni(){{
  palestraSet = new Set(tempSet);
  saveSettings();
  updateMain();
  const toggleEl = document.getElementById('toggleAutoDay');
  if(toggleEl) saveAutoDay(toggleEl.checked);
  clearUnsaved();
  const b = document.querySelector('#subpage-piano .apply-btn');
  if(b){{b.textContent='✅ Salvato!'; setTimeout(()=>b.textContent='✅ Salva', 1500);}}
}}

function loadImpostazioniIntoUI(){{
  // Ricarica dati da localStorage nella UI
  tempSet = new Set(palestraSet);
  updateSettingsPanel();
  updateMain();
  const toggleEl = document.getElementById('toggleAutoDay');
  if(toggleEl) toggleEl.checked = loadAutoDay();
  clearUnsaved();
}}

function checkUnsavedAndGoBack(){{
  if(hasUnsaved){{
    pendingNavAction = () => hideSubpage();
    openModal();
  }} else {{
    hideSubpage();
  }}
}}

function checkUnsavedAndNav(name, btn){{
  if(hasUnsaved){{
    pendingNavAction = () => {{ hideSubpage(); showPage(name, btn); }};
    openModal();
  }} else {{
    hideSubpage();
    showPage(name, btn);
  }}
}}

function openModal(){{ document.getElementById('unsavedModal').classList.add('open'); }}
function closeModal(){{ document.getElementById('unsavedModal').classList.remove('open'); pendingNavAction = null; }}
function confirmLeave(){{
  document.getElementById('unsavedModal').classList.remove('open');
  loadImpostazioniIntoUI(); // ripristina UI ai valori salvati
  if(pendingNavAction){{ pendingNavAction(); pendingNavAction = null; }}
}}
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

function showPage(name, btn) {{
  const anySubpageOpen = document.querySelector('.subpage.active');
  if(anySubpageOpen && hasUnsaved){{
    checkUnsavedAndNav(name, btn);
    return;
  }}
  document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
  document.querySelectorAll('.nav-item').forEach(b => b.classList.remove('active'));
  document.getElementById('page-' + name).classList.add('active');
  btn.classList.add('active');
  hideSubpage();
  if(name === 'prodotti') prodottiInit();
}}
function showSubpage(id) {{
  document.getElementById('utente-main').style.display = 'none';
  document.querySelectorAll('.subpage').forEach(p => p.classList.remove('active'));
  document.getElementById(id).classList.add('active');
  if(id === 'subpage-piano') loadImpostazioniIntoUI();
}}
function hideSubpage() {{
  document.querySelectorAll('.subpage').forEach(p => p.classList.remove('active'));
  const main = document.getElementById('utente-main');
  if (main) main.style.display = 'block';
}}
// ── PRODOTTI NAV ──────────────────────────────────────────────────────────────
function showSecTab(tab, btn) {{
  document.querySelectorAll('.sec-tab').forEach(b => b.classList.remove('active'));
  document.querySelectorAll('.sec-content').forEach(c => c.classList.remove('active'));
  btn.classList.add('active');
  document.getElementById('seccontent-' + tab).classList.add('active');
}}

function hideProdDetail() {{
  document.getElementById('prod-detail').classList.remove('active');
  document.getElementById('prodotti-main').style.display = 'block';
}}

function artFiltra(tipo, btn) {{
  document.querySelectorAll('.art-filtro').forEach(b => b.classList.remove('active'));
  btn.classList.add('active');
  document.querySelectorAll('#art-table tr[data-tipo]').forEach(row => {{
    row.style.display = (tipo === 'tutti' || row.dataset.tipo === tipo) ? '' : 'none';
  }});
}}

// ── PRODOTTI FILTRI ────────────────────────────────────────────────────────────
const _filtSel = {{categoria:[], macro:[], stagione:[]}}; let _raggrupp = 'categoria';
let _prodFlat = null;

function buildProdFlat() {{
  const map = {{}};
  ['primavera','estate','autunno','inverno'].forEach(stagione => {{
    STAGIONALE[stagione].prodotti.forEach(p => {{
      const key = p.nome + '_' + p.categoria;
      if (!map[key]) map[key] = {{nome:p.nome, categoria:p.categoria, macro:p.macro, stagioni:[stagione], mesi:p.mesi}};
      else if (!map[key].stagioni.includes(stagione)) map[key].stagioni.push(stagione);
    }});
  }});
  return Object.values(map);
}}

function getProdFlat() {{
  if (!_prodFlat) _prodFlat = buildProdFlat();
  return _prodFlat;
}}

function toggleDropdown(id) {{
  const panel = document.getElementById('fp-' + id);
  if (!panel) return;
  const isOpen = panel.classList.contains('open');
  closeAllDropdowns();
  if (!isOpen) panel.classList.add('open');
}}
function closeAllDropdowns() {{
  document.querySelectorAll('.filt-panel').forEach(p => p.classList.remove('open'));
}}
function filterOpts(id, q) {{
  document.querySelectorAll('#fo-' + id + ' label').forEach(l => {{
    l.style.display = l.textContent.toLowerCase().includes(q.toLowerCase()) ? '' : 'none';
  }});
}}
function updateCount(id) {{
  const checks = [...document.querySelectorAll('#fo-' + id + ' input:checked')];
  const badge = document.getElementById('fc-' + id);
  const btn = document.getElementById('fb-' + id);
  if (badge) {{ badge.textContent = checks.length; badge.classList.toggle('visible', checks.length > 0); }}
  if (btn) btn.classList.toggle('active', checks.length > 0);
  // Auto-apply
  _filtSel[id] = checks.map(cb => cb.value);
  aggiornaVistaProdotti();
}}
function deselectAll(id) {{
  document.querySelectorAll('#fo-' + id + ' input[type=checkbox]').forEach(cb => cb.checked = false);
  _filtSel[id] = [];
  const badge = document.getElementById('fc-' + id);
  const btn = document.getElementById('fb-' + id);
  if (badge) {{ badge.textContent = '0'; badge.classList.remove('visible'); }}
  if (btn) btn.classList.remove('active');
  aggiornaVistaProdotti();
}}
function applyFilt(id) {{
  _filtSel[id] = [...document.querySelectorAll('#fo-' + id + ' input:checked')].map(cb => cb.value);
  closeAllDropdowns();
  aggiornaVistaProdotti();
}}
function resetFiltri() {{
  ['categoria','macro','stagione'].forEach(id => {{
    document.querySelectorAll('#fo-' + id + ' input[type=checkbox]').forEach(cb => cb.checked = false);
    _filtSel[id] = [];
    const badge = document.getElementById('fc-' + id);
    const btn = document.getElementById('fb-' + id);
    if (badge) {{ badge.textContent = '0'; badge.classList.remove('visible'); }}
    if (btn) btn.classList.remove('active');
  }});
  const toggle = document.getElementById('filtroNow');
  if (toggle) toggle.checked = false;
  aggiornaVistaProdotti();
}}
function selectRaggrupp(val) {{
  _raggrupp = val;
  const labels = {{categoria:'Categoria', macro:'Macro', nessuno:'Nessuno'}};
  const el = document.getElementById('raggrupp-label');
  if (el) el.textContent = labels[val];
  document.querySelectorAll('#fo-raggrupp label').forEach(l => {{
    l.classList.toggle('rag-selected', l.dataset.val === val);
  }});
  closeAllDropdowns();
  const q = document.getElementById('stagSearch')?.value || '';
  if (q.trim()) {{
    prodFiltra(q);
  }} else {{
    aggiornaVistaProdotti();
  }}
}}
document.addEventListener('click', e => {{ if (!e.target.closest('.filt-wrap')) closeAllDropdowns(); }});

function _leggenda() {{
  return `<div class="stag-leggenda">
    <div class="stag-leg-item"><span class="stag-leg-dot" style="background:#63b3ed"></span>Tutto l'anno</div>
    <div class="stag-leg-item"><span class="stag-leg-dot" style="background:#38a169"></span>In stagione</div>
    <div class="stag-leg-item"><span class="stag-leg-dot" style="background:#d69e2e"></span>Inizio stagione</div>
    <div class="stag-leg-item"><span class="stag-leg-dot" style="background:#dd6b20"></span>Fine stagione</div>
    <div class="stag-leg-item"><span class="stag-leg-dot" style="background:#cbd5e0"></span>Fuori stagione</div>
  </div>`;
}}

function renderProdotti(prodotti) {{
  if (!prodotti || prodotti.length === 0) return '<div class="no-results">Nessun prodotto trovato</div>';
  if (_raggrupp === 'nessuno') {{
    return `<div class="stag-categoria"><div class="stag-products">${{prodotti.map(p => renderChip(p)).join('')}}</div></div>` + _leggenda();
  }}
  const groupKey = _raggrupp === 'macro' ? 'macro' : 'categoria';
  const infoObj  = _raggrupp === 'macro' ? MACRO_INFO : CAT_INFO;
  const gruppi = {{}};
  prodotti.forEach(p => {{
    const k = p[groupKey];
    if (!gruppi[k]) gruppi[k] = [];
    gruppi[k].push(p);
  }});
  const chiavi = Object.keys(gruppi);
  return chiavi.map(k => {{
    const info = infoObj[k] || {{icon: '📦', label: k}};
    return `<div class="stag-categoria">
      <div class="stag-cat-header"><span class="stag-cat-icon">${{info.icon}}</span><span class="stag-cat-title">${{info.label}}</span></div>
      <div class="stag-products">${{gruppi[k].map(p => renderChip(p)).join('')}}</div>
    </div>`;
  }}).join('') + _leggenda();
}}

function _applicaFiltri(prodotti) {{
  const now = new Date().getMonth() + 1;
  const soloOra = document.getElementById('filtroNow')?.checked;
  if (_filtSel.stagione.length > 0) prodotti = prodotti.filter(p => p.stagioni.some(s => _filtSel.stagione.includes(s)));
  if (_filtSel.categoria.length > 0) prodotti = prodotti.filter(p => _filtSel.categoria.includes(p.categoria));
  if (_filtSel.macro.length > 0) prodotti = prodotti.filter(p => _filtSel.macro.includes(p.macro));
  if (soloOra) prodotti = prodotti.filter(p => {{
    const nums = p.mesi.map(s => typeof s === 'string' ? MESI_NUM[s] : s);
    return nums.includes(now);
  }});
  return prodotti;
}}

function aggiornaVistaProdotti() {{
  const prodotti = _applicaFiltri(getProdFlat());
  const countEl = document.getElementById('prod-count');
  if (countEl) countEl.textContent = prodotti.length + ' prodott' + (prodotti.length === 1 ? 'o' : 'i');
  const hasFilters = _filtSel.categoria.length > 0 || _filtSel.macro.length > 0 || _filtSel.stagione.length > 0 || document.getElementById('filtroNow')?.checked;
  const resetBtn = document.getElementById('reset-filtri-btn');
  if (resetBtn) resetBtn.style.display = hasFilters ? 'inline' : 'none';
  const grid = document.getElementById('prod-grid');
  if (grid) grid.innerHTML = renderProdotti(prodotti);
}}

function prodFiltra(q) {{
  const bar = document.getElementById('stagSearchBar');
  if (bar) bar.classList.toggle('has-text', q.length > 0);
  const grid = document.getElementById('prod-grid');
  const results = document.getElementById('prod-search-results');
  if (!q.trim()) {{ prodClear(); return; }}
  if (grid) grid.style.display = 'none';
  if (results) results.classList.add('active');
  const qLow = q.toLowerCase();
  const trovati = _applicaFiltri(getProdFlat()).filter(p => p.nome.toLowerCase().includes(qLow));
  if (results) results.innerHTML = renderProdotti(trovati);
}}

function prodClear() {{
  const el = document.getElementById('stagSearch');
  if (el) el.value = '';
  const bar = document.getElementById('stagSearchBar');
  if (bar) bar.classList.remove('has-text');
  const results = document.getElementById('prod-search-results');
  if (results) results.classList.remove('active');
  const grid = document.getElementById('prod-grid');
  if (grid) {{ grid.style.display = 'block'; aggiornaVistaProdotti(); }}
}}

function showProdDetail(pJson) {{
  const p = typeof pJson === 'string' ? JSON.parse(pJson) : pJson;
  document.getElementById('prodotti-main').style.display = 'none';
  document.getElementById('prod-detail').classList.add('active');
  document.getElementById('prod-detail-nome').textContent = p.nome;
  const cat = CAT_INFO[p.categoria];
  const cls = chipClass(p.mesi);
  const clsLabel = {{'in-stagione':'In stagione','inizio-stagione':'Inizio stagione','fine-stagione':'Fine stagione','fuori-stagione':'Fuori stagione'}}[cls];
  const stagLabel = p.stagioni.map(s => STAGIONALE[s].label).join(' · ');
  document.getElementById('prod-detail-content').innerHTML = `
    <div style="padding:0 16px">
      <div style="display:flex;gap:8px;margin-bottom:16px;flex-wrap:wrap">
        <span style="background:#f7fafc;border:1.5px solid #e2e8f0;border-radius:20px;padding:4px 12px;font-size:.82em">${{cat.icon}} ${{cat.label}}</span>
        <span class="stag-chip ${{cls}}" style="border-radius:20px;padding:4px 12px;font-size:.82em">${{clsLabel}}</span>
        <span style="background:#f7fafc;border:1.5px solid #e2e8f0;border-radius:20px;padding:4px 12px;font-size:.82em">${{MACRO_INFO[p.macro]?.icon}} ${{MACRO_INFO[p.macro]?.label}}</span>
      </div>
      <div class="utente-section" style="margin:0 0 12px">
        <div class="utente-section-title">Stagionalità</div>
        <div style="padding:12px 16px;display:flex;flex-direction:column;gap:10px">
          <div>${{renderChip(p)}}</div>
          <div style="font-size:.78em;color:#718096">${{stagLabel}}</div>
        </div>
      </div>
      <div class="utente-section" style="margin:0 0 12px">
        <div class="utente-section-title">Valori nutrizionali (per 100g)</div>
        <div style="padding:12px 16px;font-size:.8em;color:#a0aec0;font-style:italic">~ Valori da fonti standard — verranno aggiornati dagli articoli collegati</div>
      </div>
      <div class="utente-section" style="margin:0">
        <div class="utente-section-title">Articoli collegati</div>
        <div style="padding:14px 16px;font-size:.82em;color:#a0aec0;font-style:italic">Nessun articolo collegato — funzionalità in arrivo</div>
      </div>
    </div>`;
}}

function prodottiInit() {{
  aggiornaVistaProdotti();
  document.getElementById('ptab-prodotti').click();
}}
function saveAutoDay(val) {{
  try {{ localStorage.setItem('dieta_autoday', val ? '1' : '0'); }} catch(e) {{}}
}}
function loadAutoDay() {{
  try {{
    const v = localStorage.getItem('dieta_autoday');
    if (v === null) return false; // default: OFF
    return v === '1';
  }} catch(e) {{ return false; }}
}}
// ── STAGIONALITÀ ─────────────────────────────────────────────────────────────
const MESI_NOMI = ['Gen','Feb','Mar','Apr','Mag','Giu','Lug','Ago','Set','Ott','Nov','Dic'];

{_JS_CONSTANTS}








function getStagioneCorrente() {{
  const m = new Date().getMonth() + 1;
  if (m >= 3 && m <= 5) return 'primavera';
  if (m >= 6 && m <= 8) return 'estate';
  if (m >= 9 && m <= 11) return 'autunno';
  return 'inverno';
}}

function chipClass(mesi) {{
  if (!mesi || mesi.length === 12) return 'tutto-anno';
  const m = new Date().getMonth() + 1;
  const nums = mesi.map(s => typeof s === 'string' ? MESI_NUM[s] : s);
  if (!nums.includes(m)) return 'fuori-stagione';
  const idx = nums.indexOf(m);
  if (idx === 0) return 'inizio-stagione';
  if (idx === nums.length - 1) return 'fine-stagione';
  return 'in-stagione';
}}

function mesiStr(mesi) {{
  if (!mesi || mesi.length === 0 || mesi.length === 12) return '';
  const cap = s => s.charAt(0).toUpperCase() + s.slice(1);
  if (typeof mesi[0] === 'string') {{
    const primo = cap(mesi[0]), ultimo = cap(mesi[mesi.length-1]);
    return primo === ultimo ? primo : `${{primo}} · ${{ultimo}}`;
  }}
  const primo = MESI_NOMI[mesi[0]-1], ultimo = MESI_NOMI[mesi[mesi.length-1]-1];
  return primo === ultimo ? primo : `${{primo}} · ${{ultimo}}`;
}}

function renderChip(p) {{
  const cls = chipClass(p.mesi);
  const pJson = JSON.stringify({{nome:p.nome, categoria:p.categoria, stagioni:p.stagioni, mesi:p.mesi}});
  return `<div class="stag-chip-wrap" onclick='showProdDetail(${{JSON.stringify({{nome:p.nome,categoria:p.categoria,stagioni:p.stagioni,mesi:p.mesi}})}})'>
    <span class="stag-chip ${{cls}}">
      <span class="stag-chip-nome">${{p.nome}}</span>
      <span class="stag-chip-mesi">${{mesiStr(p.mesi)}}</span>
    </span>
  </div>`;
}}

function stagBuildSeasons() {{
  ['primavera','estate','autunno','inverno'].forEach(stagione => {{
    const el = document.getElementById('stag-' + stagione);
    if (!el) return;
    const tab = document.getElementById('stab-' + stagione);
    if (tab) tab.textContent = STAGIONALE[stagione].label;
    const bycat = {{}};
    STAGIONALE[stagione].prodotti.forEach(p => {{
      if (!bycat[p.categoria]) bycat[p.categoria] = [];
      bycat[p.categoria].push(p);
    }});
    el.innerHTML = CAT_ORDER.filter(cat => bycat[cat]).map(cat => {{
      const info = CAT_INFO[cat];
      return `<div class="stag-categoria">
        <div class="stag-cat-header"><span class="stag-cat-icon">${{info.icon}}</span><span class="stag-cat-title">${{info.label}}</span></div>
        <div class="stag-products">${{bycat[cat].map(p => renderChip(p)).join('')}}</div>
      </div>`;
    }}).join('') + `<div class="stag-leggenda">
      <div class="stag-leg-item"><span class="stag-leg-dot" style="background:#63b3ed"></span>Tutto l'anno</div>
      <div class="stag-leg-item"><span class="stag-leg-dot" style="background:#38a169"></span>In stagione</div>
      <div class="stag-leg-item"><span class="stag-leg-dot" style="background:#d69e2e"></span>Inizio stagione</div>
      <div class="stag-leg-item"><span class="stag-leg-dot" style="background:#dd6b20"></span>Fine stagione</div>
      <div class="stag-leg-item"><span class="stag-leg-dot" style="background:#cbd5e0"></span>Fuori stagione</div>
    </div>`;
  }});
}}

function stagShowSeason(stagione, btn) {{
  document.querySelectorAll('.stag-season').forEach(s => s.classList.remove('active'));
  document.querySelectorAll('.stag-tab').forEach(b => b.classList.remove('active'));
  document.getElementById('stag-' + stagione).classList.add('active');
  btn.classList.add('active');
  document.getElementById('stag-seasons').style.display = 'block';
  document.getElementById('stag-search-results').classList.remove('active');
}}

function stagFiltra(q) {{
  const bar = document.getElementById('stagSearchBar');
  bar.classList.toggle('has-text', q.length > 0);
  if (!q.trim()) {{ stagClear(); return; }}
  document.getElementById('stag-seasons').style.display = 'none';
  const resultsEl = document.getElementById('stag-search-results');
  resultsEl.classList.add('active');
  const qLow = q.toLowerCase();
  let html = '', found = 0;
  ['primavera','estate','autunno','inverno'].forEach(stagione => {{
    let stagHtml = '';
    ['frutta','verdura','pesce'].forEach(cat => {{
      const matches = STAGIONALE[stagione][cat].filter(p => p.nome.toLowerCase().includes(qLow));
      if (matches.length) {{
        const info = CAT_INFO[cat];
        stagHtml += `<div style="margin-bottom:8px">
          <div style="font-size:.72em;color:#a0aec0;margin-bottom:6px">${{info.icon}} ${{info.label}}</div>
          <div class="stag-products">${{matches.map(p => renderChip(p)).join('')}}</div>
        </div>`;
        found += matches.length;
      }}
    }});
    if (stagHtml) {{
      html += `<div class="search-group">
        <div class="search-group-title">${{STAGIONALE[stagione].label}}</div>
        ${{stagHtml}}
      </div>`;
    }}
  }});
  resultsEl.innerHTML = found ? html : '<div class="no-results">Nessun prodotto trovato</div>';
}}

function stagClear() {{
  document.getElementById('stagSearch').value = '';
  document.getElementById('stagSearchBar').classList.remove('has-text');
  document.getElementById('stag-search-results').classList.remove('active');
  document.getElementById('stag-seasons').style.display = 'block';
}}

function stagInit() {{
  stagBuildSeasons();
  const stagione = getStagioneCorrente();
  const tab = document.getElementById('stab-' + stagione);
  if (tab) stagShowSeason(stagione, tab);
}}
updateMain(); updateSettingsPanel();
const map={{0:6,1:0,2:1,3:2,4:3,5:4,6:5}};
const autoDay = loadAutoDay();
const toggleEl = document.getElementById('toggleAutoDay');
if (toggleEl) {{
  toggleEl.checked = autoDay;
  toggleEl.addEventListener('change', markUnsaved);
}}
if (autoDay) {{
  const todayIdx=map[new Date().getDay()];
  const todayBtn=document.getElementById('nb'+todayIdx);
  if(todayBtn)showDay(todayIdx,todayBtn);else showDay(0,document.getElementById('nb0'));
}} else {{
  showDay(0, document.getElementById('nb0'));
}}
</script>
</body>
</html>'''

with open('/mnt/user-data/outputs/poc_dieta_estate.html','w') as f:
    f.write(HTML)
print(f"✅ File scritto! {len(HTML)} caratteri")

# QUESTO BLOCCO VIENE AGGIUNTO ALLA FINE DEL FILE ESISTENTE
# NON ESEGUIRE STANDALONE
