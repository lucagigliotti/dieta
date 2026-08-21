#!/usr/bin/env python3
"""
Build script per piano dieta.
Sorgenti in src/ → genera ../index.html
"""
import json, os, sys

BASE    = os.path.dirname(os.path.abspath(__file__))   # src/
OUT     = os.path.join(BASE, '..', 'index.html')        # ../index.html

def load(path):
    with open(os.path.join(BASE, path), encoding='utf-8') as f:
        return json.load(f)

def validate(data):
    try:
        import jsonschema
        pairs = [('prodotti','data/schemas/prodotto.schema.json'),
                 ('articoli','data/schemas/articolo.schema.json'),
                 ('pasti',   'data/schemas/pasto.schema.json'),
                 ('piani',   'data/schemas/piano.schema.json')]
        for key, sf in pairs:
            schema = load(sf)
            for item in data[key]:
                jsonschema.validate(item, schema)
        print("✅ Validazione schema OK")
    except ImportError:
        print("⚠️  jsonschema non installato")
    except Exception as e:
        print(f"❌ Errore validazione: {e}"); sys.exit(1)

def check_pasti_consistency(data):
    """Ricalcola i valori_totali di ogni pasto dai componenti (articoli/prodotti)
    e segnala eventuali scostamenti rispetto ai valori salvati in pasti.json."""
    articoli_map = {a['id']: a for a in data['articoli']}
    prodotti_map = {p['id']: p for p in data['prodotti']}
    problemi = []
    for pasto in data['pasti']:
        if not pasto['componenti']:
            continue
        tot = {'kcal': 0.0, 'proteine': 0.0, 'carboidrati': 0.0, 'grassi': 0.0, 'fibre': 0.0}
        mancanti = []
        for c in pasto['componenti']:
            v100 = None
            prd = prodotti_map.get(c['prodotto_ref'])
            # override esplicito sul componente > default dichiarato sul prodotto > generico del prodotto
            art_ref = c.get('articolo_ref') or (prd.get('default_articolo_ref') if prd else None)
            if art_ref:
                art = articoli_map.get(art_ref)
                v100 = art['valori_per_100g'] if art else None
            if v100 is None:
                v100 = prd.get('valori_per_100g') if prd else None
            if v100 is None:
                mancanti.append(c.get('articolo_ref') or c.get('prodotto_ref'))
                continue
            fattore = c['quantita_g'] / 100.0
            for k in tot:
                tot[k] += v100[k] * fattore
        if mancanti:
            problemi.append(f"⚠️  {pasto['id']} ({pasto['nome']}): valori nutrizionali mancanti per {mancanti}")
            continue
        for k in tot:
            atteso = tot[k]
            salvato = pasto['valori_totali'][k]
            if abs(atteso - salvato) > max(2, salvato * 0.05):
                problemi.append(
                    f"⚠️  {pasto['id']} ({pasto['nome']}): {k} calcolato={atteso:.1f} vs salvato={salvato} "
                    f"(differenza {atteso - salvato:+.1f})")
    if problemi:
        print(f"⚠️  {len(problemi)} scostamenti trovati tra pasti.json e i valori ricalcolati dai componenti:")
        for p in problemi:
            print("   " + p)
    else:
        print("✅ Consistenza pasti/componenti OK (nessuno scostamento rilevante)")

def load_all():
    return {
        'prodotti':      load('data/prodotti.json')['prodotti'],
        'articoli':      load('data/articoli.json')['articoli'],
        'pasti':         load('data/pasti.json')['pasti'],
        'piani':         load('data/piani.json')['piani'],
        'categorie':     load('data/domini/categorie.json')['categorie'],
        'macro':         load('data/domini/macronutrienti.json')['macronutrienti'],
        'stagioni':      load('data/domini/stagioni.json')['stagioni'],
        'difficolta':    load('data/domini/difficolta.json')['difficolta'],
        'momenti':       load('data/domini/momenti_pasto.json')['momenti_pasto'],
        'tipi_giornata': load('data/domini/tipi_giornata.json')['tipi_giornata'],
    }

def gen_stagionale(prodotti, stagioni):
    season_months = {s['nome']: set(s['mesi']) for s in stagioni}
    season_labels = {
        'primavera': '🌸 Primavera (Mar · Mag)',
        'estate':    '☀️ Estate (Giu · Ago)',
        'autunno':   '🍂 Autunno (Set · Nov)',
        'inverno':   '❄️ Inverno (Dic · Feb)',
    }
    result = {}
    for s in ['primavera','estate','autunno','inverno']:
        result[s] = {
            'label': season_labels[s],
            'prodotti': [
                {'id':p['id'],'nome':p['nome'],'mesi':p['mesi'],'categoria':p['categoria'],'macro':p['macro']}
                for p in prodotti if set(p['mesi']) & season_months[s]
            ]
        }
    return result

def gen_js_data(data):
    stagionale     = gen_stagionale(data['prodotti'], data['stagioni'])
    cat_info       = {c['nome']: {'icon':c['icona'],'label':c['label']} for c in data['categorie']}
    macro_info     = {m['nome']: {'icon':m['icona'],'label':m['label']} for m in data['macro']}
    cat_order      = [c['nome'] for c in data['categorie']]
    macro_order    = [m['nome'] for m in data['macro']]
    diff_rules     = [{'nome':d['nome'],'min':d['tempo_min'],'max':d['tempo_max']} for d in data['difficolta']]
    prodotti_map   = {p['id']:{'nome':p['nome'],'categoria':p['categoria'],'default_articolo_ref':p.get('default_articolo_ref'),'articoli_collegati':p.get('articoli_collegati', [])} for p in data['prodotti']}
    prodotti_nutr  = {p['id']:{'valori_per_100g':p['valori_per_100g'],'fonte_dati':p.get('fonte_dati','standard')}
                       for p in data['prodotti'] if 'valori_per_100g' in p}
    tipo_art       = {'comprato':{'icon':'🛒','label':'Comprato'},'homemade':{'icon':'🏠','label':'Home made'}}
    fonte_info     = {'etichetta':{'simbolo':'✓','label':'Etichetta'},'standard':{'simbolo':'~','label':'Standard'},'calcolato':{'simbolo':'∑','label':'Calcolato'}}
    momenti_info   = {m['nome']:{'icon':m['icona'],'label':m['label'],'ordine':m['ordine']} for m in data['momenti']}
    tipi_giornata  = {t['nome']:{'icon':t['icona'],'label':t['label'],'target_kcal':t['target_kcal']} for t in data['tipi_giornata']}
    pasti_map      = {p['id']: p for p in data['pasti']}
    piano          = data['piani'][0] if data['piani'] else None
    j = json.dumps
    lines = [
        f"const STAGIONALE = {j(stagionale, ensure_ascii=False)};",
        f"const CAT_INFO = {j(cat_info, ensure_ascii=False)};",
        f"const MACRO_INFO = {j(macro_info, ensure_ascii=False)};",
        f"const CAT_ORDER = {j(cat_order)};",
        f"const MACRO_ORDER = {j(macro_order)};",
        f"const DIFFICOLTA_RULES = {j(diff_rules)};",
        f"const MESI_ABBR = {j(['gen','feb','mar','apr','mag','giu','lug','ago','set','ott','nov','dic'])};",
        "const MESI_NUM = {gen:1,feb:2,mar:3,apr:4,mag:5,giu:6,lug:7,ago:8,set:9,ott:10,nov:11,dic:12};",
        "const MESI_NOMI = ['Gen','Feb','Mar','Apr','Mag','Giu','Lug','Ago','Set','Ott','Nov','Dic'];",
        f"const ARTICOLI = {j(data['articoli'], ensure_ascii=False)};",
        f"const PRODOTTI_MAP = {j(prodotti_map, ensure_ascii=False)};",
        f"const PRODOTTI_NUTRIENTI = {j(prodotti_nutr, ensure_ascii=False)};",
        f"const TIPO_ART_INFO = {j(tipo_art, ensure_ascii=False)};",
        f"const FONTE_INFO = {j(fonte_info, ensure_ascii=False)};",
        f"const MOMENTI_INFO = {j(momenti_info, ensure_ascii=False)};",
        f"const TIPI_GIORNATA_INFO = {j(tipi_giornata, ensure_ascii=False)};",
        f"const PASTI = {j(pasti_map, ensure_ascii=False)};",
        f"const PIANO = {j(piano, ensure_ascii=False)};",
    ]
    return '\n'.join(lines)

def build():
    data   = load_all()
    validate(data)
    check_pasti_consistency(data)
    js_data = gen_js_data(data)
    with open(os.path.join(BASE, 'app.js'), encoding='utf-8') as f:
        js_app = f.read()
    with open(os.path.join(BASE, 'template.html'), encoding='utf-8') as f:
        template = f.read()
    html = template.replace('__JS_DATA__', js_data).replace('__JS_APP__', js_app)
    with open(OUT, 'w', encoding='utf-8') as f:
        f.write(html)
    print(f"✅ {len(html)} caratteri → {os.path.abspath(OUT)}")

if __name__ == '__main__':
    build()
