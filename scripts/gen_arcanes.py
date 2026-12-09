"""產生 web/js/arcanes-data.js（賦能清單）。只用 Python 標準函式庫，不需安裝套件。

用法：python scripts/gen_arcanes.py

資料來源：
- 名稱、效果（中英文）：Warframe 官方 PublicExport（ExportRelicArcane_en / _tc）
- 裝備分類、掉落來源與機率：WFCD warframe-items（data/json/Arcanes.json）
兩者以 uniqueName 對齊。DE 推出新賦能後重跑一次即可。
- Loid 賦能組合包：官方資料沒有，手動維護在 COLLECTIONS（依 Warframe Wiki）
"""
import json
import lzma
import re
import sys
import urllib.request
from datetime import date
from pathlib import Path

PE = 'https://content.warframe.com/PublicExport/'
WFCD = 'https://raw.githubusercontent.com/WFCD/warframe-items/master/data/json/Arcanes.json'
OUT = Path(__file__).resolve().parent.parent / 'web' / 'js' / 'arcanes-data.js'

# WFCD 的 type → 網站分類（弓、霰彈槍各只有一個，併進主武器）
CATEGORY = {
    'Warframe Arcane': 'frame',
    'Primary Arcane': 'primary', 'Bow Arcane': 'primary', 'Shotgun Arcane': 'primary',
    'Secondary Arcane': 'secondary',
    'Melee Arcane': 'melee',
    'Operator Arcane': 'operator',
    'Amp Arcane': 'amp',
    'Zaw Arcane': 'zaw',
    'Kitgun Arcane': 'kitgun',
}
RARITY = {'COMMON': 0, 'UNCOMMON': 1, 'RARE': 2, 'LEGENDARY': 3}

# WFCD 掉落資料沒收錄的取得方式（依 Warframe Wiki 補上；機率 100 = 購買／兌換）
# Pax 系列：Rude Zuud，索拉里斯聯盟 5 階「Old Mate」，每個 10,000 聲望（wiki.warframe.com/w/Pax_Bolt 等）
EXTRA_DROPS = {
    'Pax Bolt': [['Solaris United (Rude Zuud), Old Mate', 100]],
    'Pax Charge': [['Solaris United (Rude Zuud), Old Mate', 100]],
    'Pax Soar': [['Solaris United (Rude Zuud), Old Mate', 100]],
}


# Loid 的賦能組合包（Arcane Collection，200 虛光塵（Vosfor）+ 50,000 星幣，一包 3 個）：官方掉落表沒有，
# 依 Warframe Wiki（wiki.warframe.com/w/Loid_(Original)，2026-10-19 版）整理。
# 格式：組合包 → [(單一賦能每欄機率 %, [賦能...]), ...]
COLLECTIONS = {
    'Cavia': [
        (22.5, ['Melee Fortification', 'Melee Retaliation']),
        (5.56, ['Arcane Battery', 'Arcane Ice Storm', 'Melee Afflictions', 'Melee Animosity', 'Melee Exposure',
                'Melee Influence', 'Melee Vortex', 'Secondary Fortifier', 'Secondary Surge']),
        (2.5, ['Melee Crescendo', 'Melee Duplicate']),
    ],
    'Duviri': [
        (22.5, ['Arcane Intention', 'Magus Aggress']),
        (7.14, ['Arcane Power Ramp', 'Primary Blight', 'Primary Exhilarate', 'Primary Obstruct', 'Shotgun Vendetta',
                'Akimbo Slip Shot', 'Secondary Outburst']),
        (1.67, ['Arcane Reaper', 'Longbow Sharpshot', 'Secondary Shiver']),
    ],
    'Eidolon': [
        (6.67, ['Arcane Consequence', 'Arcane Ice', 'Arcane Momentum', 'Arcane Nullifier', 'Arcane Tempo', 'Arcane Warmth']),
        (2.69, ['Arcane Acceleration', 'Arcane Agility', 'Arcane Awakening', 'Arcane Deflection', 'Arcane Eruption',
                'Arcane Guardian', 'Arcane Healing', 'Arcane Phantasm', 'Arcane Resistance', 'Arcane Strike',
                'Arcane Trickery', 'Arcane Velocity', 'Arcane Victory']),
        (2.5, ['Arcane Aegis', 'Arcane Arachne', 'Arcane Avenger', 'Arcane Fury', 'Arcane Precision', 'Arcane Pulse',
               'Arcane Rage', 'Arcane Ultimatum']),
        (1.67, ['Arcane Barrier', 'Arcane Energize', 'Arcane Grace']),
    ],
    'Holdfasts': [
        (5.26, ['Arcane Blessing', 'Arcane Rise', 'Molt Augmented', 'Molt Efficiency', 'Molt Reconstruct', 'Molt Vigor',
                'Fractalized Reset', 'Primary Frostbite', 'Cascadia Accuracy', 'Cascadia Empowered', 'Cascadia Flare',
                'Cascadia Overcharge', 'Conjunction Voltage', 'Emergence Dissipate', 'Emergence Renewed',
                'Emergence Savior', 'Eternal Eradicate', 'Eternal Logistics', 'Eternal Onslaught']),
    ],
    'Höllvania': [
        (11.88, ['Arcane Bellicose', 'Arcane Camisado', 'Arcane Crepuscular', 'Arcane Impetus', 'Arcane Truculence',
                 'Melee Doughty', 'Primary Crux', 'Secondary Enervate']),
        (1.67, ['Arcane Escapist', 'Arcane Hot Shot', 'Arcane Universal Fallout']),
    ],
    'Necralisk': [
        (8.33, ['Arcane Double Back', 'Arcane Steadfast', 'Theorem Contagion', 'Theorem Demulcent', 'Theorem Infection',
                'Primary Plated Round', 'Secondary Encumber', 'Secondary Kinship', 'Residual Boils', 'Residual Malodor',
                'Residual Shock', 'Residual Viremia']),
    ],
    'Ostron': [
        (15, ['Magus Husk', 'Magus Vigor', 'Virtuos Null', 'Virtuos Tempo']),
        (4.29, ['Exodia Triumph', 'Exodia Valor', 'Magus Cadence', 'Magus Cloud', 'Magus Replenish', 'Virtuos Fury',
                'Virtuos Strike']),
        (1.25, ['Exodia Brave', 'Exodia Force', 'Exodia Hunt', 'Exodia Might', 'Magus Elevate', 'Magus Nourish',
                'Virtuos Ghost', 'Virtuos Shadow']),
    ],
    'Solaris': [
        (8.57, ['Magus Accelerant', 'Magus Anomaly', 'Magus Drive', 'Magus Firewall', 'Magus Overload', 'Virtuos Spike',
                'Virtuos Surge']),
        (7.5, ['Magus Glitch', 'Magus Repair', 'Virtuos Forge', 'Virtuos Trojan']),
        (1.25, ['Pax Bolt', 'Pax Charge', 'Pax Seeker', 'Pax Soar', 'Magus Destruct', 'Magus Lockdown', 'Magus Melt',
                'Magus Revert']),
    ],
    'Steel': [
        (9.09, ['Arcane Blade Charger', 'Arcane Bodyguard', 'Arcane Pistoleer', 'Arcane Primary Charger', 'Arcane Tanker',
                'Primary Deadhead', 'Primary Dexterity', 'Primary Merciless', 'Secondary Deadhead', 'Secondary Dexterity',
                'Secondary Merciless']),
    ],
}


def collection_drops():
    """賦能英文名 → [[來源, 機率], ...]"""
    out = {}
    for pack, groups in COLLECTIONS.items():
        for chance, names in groups:
            for n in names:
                out.setdefault(n, []).append(['Loid Arcane Collection: ' + pack, chance])
    return out


def unreleased(a):
    """遊戲檔案裡有、但沒推出過的賦能（例如 Arcane Defense 等抗性賦能）：
    沒有分類、沒有 wiki 頁、也沒有任何取得方式，列出來只會讓人白找。"""
    return a.get('type') == 'Arcane' and not a.get('wikiAvailable') and not a.get('drops')


def get(url):
    with urllib.request.urlopen(url, timeout=120) as r:
        return r.read()


def lzma_alone(data):
    """官方索引檔是 LZMA alone 格式，結尾可能多出位元組；逐段解到出錯為止。"""
    dec = lzma.LZMADecompressor(format=lzma.FORMAT_ALONE)
    out = b''
    try:
        for i in range(0, len(data), 64):
            out += dec.decompress(data[i:i + 64])
    except lzma.LZMAError:
        pass
    return out.decode('utf-8')


def export(lang):
    index = lzma_alone(get(PE + 'index_' + lang + '.txt.lzma'))
    name = next(l for l in index.split() if l.startswith('ExportRelicArcane_'))
    raw = get(PE + 'Manifest/' + name).decode('utf-8')
    raw = re.sub(r'[\x00-\x1f]', ' ', raw)  # 官方 JSON 字串裡有未跳脫的換行
    return {x['uniqueName']: x for x in json.loads(raw)['ExportRelicArcane']}


def effect(entry):
    """滿級效果：取最後一級的說明，去掉顏色標記與「賦能復活次數」這種每個都有的行。"""
    stats = entry.get('levelStats') or []
    if not stats:
        return ''
    text = stats[-1]['stats'][0]
    text = re.sub(r'<[^>]+>', '', text)
    lines = [l.strip() for l in re.split(r'\s{2,}|\r?\n', text) if l.strip()]
    lines = [l for l in lines if '賦能復活' not in l and 'Arcane Revive' not in l]
    return '\n'.join(lines)


def main():
    print('下載官方 PublicExport…', file=sys.stderr)
    en, tc = export('en'), export('tc')
    print('下載 WFCD Arcanes.json…', file=sys.stderr)
    wfcd = json.loads(get(WFCD))

    packs = collection_drops()
    rows, missing, skipped, internal = [], [], [], []
    for a in wfcd:
        u = a['uniqueName']
        if unreleased(a):
            skipped.append(a['name'])
            continue
        if u not in en or u not in tc:
            missing.append(a['name'])
            continue
        if en[u].get('excludeFromCodex') or not en[u].get('levelStats'):
            # 遊戲內部的輔助物件（例如 Arcane Steadfast 的 …Ability1Listener ～ 4Listener），
            # 跟本體同名、沒有效果數值，官方也標成不列入圖鑑；不是另一個賦能
            internal.append(a['name'] + '（' + u.rsplit('/', 1)[-1] + '）')
            continue
        cat = CATEGORY.get(a.get('type'))
        if cat is None:
            raise SystemExit('未知的賦能類型：' + str(a.get('type')) + '（' + a['name'] + '）；請加進 CATEGORY')
        rarity = RARITY.get(en[u].get('rarity') or (a.get('rarity') or '').upper(), 0)
        drops = {}
        for d in a.get('drops') or []:
            loc, ch = d['location'], round(float(d['chance']), 2)
            drops[loc] = max(ch, drops.get(loc, 0))
        for loc, ch in EXTRA_DROPS.get(a['name'], []) + packs.get(a['name'], []):
            drops.setdefault(loc, ch)
        drops = sorted(drops.items(), key=lambda x: -x[1])
        rows.append([en[u]['name'], tc[u]['name'], cat, rarity, effect(tc[u]), [[l, c] for l, c in drops]])

    rows.sort(key=lambda r: (list(CATEGORY.values()).index(r[2]), -r[3], r[0]))
    body = json.dumps(rows, ensure_ascii=False, separators=(',', ':'))
    body = body.replace('],["', '],\n["')
    OUT.write_text(
        '/* 自動產生，請勿手改。重新產生：python scripts/gen_arcanes.py\n'
        ' * 來源：Warframe 官方 PublicExport（名稱、效果）＋ WFCD warframe-items（分類、掉落）。\n'
        ' * 每筆：[英文名, 繁中名, 分類, 稀有度 0-3, 滿級效果, [[掉落地點, 機率%], ...]]；機率 100 = 商人購買／兌換。 */\n'
        '(function (g) {\n'
        '  g.WFArcanes = { updated: ' + json.dumps(date.today().isoformat()) + ', list: ' + body + ' };\n'
        '})(window);\n',
        encoding='utf-8', newline='\n')
    print('寫入 %s：%d 個賦能' % (OUT, len(rows)), file=sys.stderr)
    if internal:
        print('內部輔助物件、已略過：' + ', '.join(internal), file=sys.stderr)
    names = [r[0] for r in rows]
    unknown = sorted(set(packs) - set(names))
    if unknown:
        raise SystemExit('COLLECTIONS 裡有對不到的賦能名稱，請檢查拼字：' + ', '.join(unknown))
    dup =sorted({n for n in names if names.count(n) > 1})
    if dup:
        raise SystemExit('有重複的賦能名稱，請檢查：' + ', '.join(dup))
    if skipped:
        print('未推出、已略過：' + ', '.join(skipped), file=sys.stderr)
    if missing:
        print('官方資料沒有、已略過：' + ', '.join(missing), file=sys.stderr)
    no_src = [r[0] for r in rows if not r[5]]
    if no_src:
        print('沒有取得方式（請查 wiki 後加進 EXTRA_DROPS）：' + ', '.join(no_src), file=sys.stderr)


if __name__ == '__main__':
    main()
