"""產生 web/js/items-data.js（遺物、取得方式頁籤的資料）。只用 Python 標準函式庫。

用法：python scripts/gen_items.py

資料來源：
- 戰甲／武器清單、配方部件、名稱（中英文）：Warframe 官方 PublicExport
- 遺物內容、任務／賞金／敵人掉落：官方掉落表 https://www.warframe.com/droptables
- 白金直購價、藍圖星幣價、引入日期，以及舊物品的部件掉落（含官方掉落表沒有的來源，例如 Simaris 任務獎勵）：
  api.warframestat.us，同一個 uniqueName 有資料才用；新物品沒有的部件掉落改從官方掉落表產生。
GitHub Actions 每天跑一次（.github/workflows/update-data.yml）。
"""
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import droptables
import wfexport

DROPTABLES = 'https://www.warframe.com/droptables'
WFSTAT = 'https://api.warframestat.us/'
OUT = Path(__file__).resolve().parent.parent / 'web' / 'js' / 'items-data.js'

# 官方 productCategory → 網站的武器分類（同 api.warframestat.us 的 category）
WEAPON_CATEGORY = {'LongGuns': 'Primary', 'Pistols': 'Secondary', 'Melee': 'Melee',
                   'SpaceGuns': 'Arch-Gun', 'SpaceMelee': 'Arch-Melee'}
# 有配方但不是一般戰甲／武器的：寵物零件、滑板、增幅器、Zaw、Kitgun 零件
EXCLUDE = re.compile(r'/Pets/|/Hoverboard/|/OperatorAmplifiers/|/ModularMelee|SUModular|InfKitGun|InfModular')
# 各地賞金 → 地點前綴（同 warframestat 的寫法，i18n.js 才翻得到）
BOUNTY_PLACE = {
    'cetusBountyRewards': 'Earth/Cetus',
    'solarisRewards': 'Venus/Orb Vallis',
    'deimosRewards': 'Deimos/Cambion Drift',
    'zarimanRewards': 'Zariman Ten Zero',
    'entratiLabRewards': "Deimos/Albrecht's Laboratories",
    'hexRewards': 'Höllvania',
    'tauRewards': 'Tau Fornax',
}


def _rot(r):
    return ', Rotation ' + r if r else ''


def _items(rewards):
    """{輪次:[..]} 或 [..] → [(輪次, 物品), ...]"""
    if isinstance(rewards, list):
        return [(x.get('rotation', ''), x) for x in rewards]
    return [(r, x) for r in rewards for x in rewards[r]]


def drop_index(drops):
    """物品名稱 → {(地點, 是否 Extra 表): 機率}（同一地點多個階段取最高）。
    「節點 (Extra)」表的地點不帶 (Extra)、跟一般表分開記（同 warframestat），relics.js 再把它標成鋼韌之道。"""
    idx = {}

    def add(name, loc, chance, extra=False):
        m = idx.setdefault(name, {})
        m[(loc, extra)] = max(round(chance, 2), m.get((loc, extra), 0))

    for planet, nodes in drops['missionRewards'].items():
        for node, m in nodes.items():
            extra = node.endswith(' (Extra)')
            base = node[:-len(' (Extra)')] if extra else node
            for r, x in _items(m['rewards']):
                add(x['itemName'], '%s/%s (%s)%s' % (planet, base, m['gameMode'], _rot(r)), x['chance'], extra)
    for t in drops['transientRewards']:
        for r, x in _items(t['rewards']):
            add(x['itemName'], t['objectiveName'] + _rot(r), x['chance'])
    for t in drops['keyRewards']:
        for r, x in _items(t['rewards']):
            add(x['itemName'], t['keyName'] + _rot(r), x['chance'])
    for key, place in BOUNTY_PLACE.items():
        for t in drops.get(key, []):
            for r, x in _items(t['rewards']):
                add(x['itemName'], '%s (%s)%s' % (place, t['bountyLevel'], _rot(r)), x['chance'])
    for e in drops['enemyBlueprints']:
        for x in e['items']:
            add(x['itemName'], e['enemy'], e['dropChance'] * x['chance'] / 100)
    return idx


def build_items(ex, drops, wfstat):
    """ex = {Warframes, Weapons, Recipes, Resources}（官方 en）→ (frames, weapons)，形狀同 api.warframestat.us"""
    recipes_of = {}
    for r in ex['Recipes']:
        recipes_of.setdefault(r['resultType'], []).append(r)
    names = {x['uniqueName']: x['name'] for k in ('Resources', 'Warframes', 'Weapons') for x in ex[k]}
    api = {x['uniqueName']: x for x in wfstat}
    relic_items = {x['itemName'] for r in drops['relics'] for x in r['rewards']}
    where = drop_index(drops)

    def official_drops(candidates):
        for n in candidates:
            if n in where:
                return [{'location': loc, 'type': n, 'chance': c} for (loc, _), c in where[n].items()]
        return []

    def item(x, kind, category):
        u = x['uniqueName']
        if u not in recipes_of or EXCLUDE.search(u):
            return None
        a = api.get(u) or {}
        api_comps = {c.get('uniqueName'): c for c in a.get('components') or []}
        # 同一物品有多份配方（例如 Detron 另有用材料直接做的）：warframestat 用的那份優先，否則選部件最多的
        recipe = max(recipes_of[u], key=lambda r: (r['uniqueName'] in api_comps,
                                                   sum('/Recipes/' in i['ItemType'] for i in r.get('ingredients') or [])))
        name = a.get('name') or re.sub(r'^<[^>]+>\s*', '', x['name'])
        prime = name.endswith(' Prime')

        def comp(cu, full, short, count, candidates):
            c = api_comps.get(cu)
            out = {'uniqueName': cu, 'name': (c or {}).get('name') or short, 'itemCount': count}
            if '/Recipes/' not in cu:
                return out  # 資源：不需要掉落地點
            rel = prime and next((n for n in candidates if n in relic_items), None)
            if rel:
                out['drops'] = [{'location': '', 'type': rel, 'chance': 0}]  # relics.js 只用 type 對遺物
            elif c and c.get('drops'):  # 不從遺物取得的 Prime（Galariak 等）也走這裡
                out['drops'] = c['drops']
            else:
                out['drops'] = official_drops(candidates)
            return out

        comps = [comp(recipe['uniqueName'], name + ' Blueprint', 'Blueprint', 1, [name + ' Blueprint'])]
        for ing in recipe.get('ingredients') or []:
            cu = ing['ItemType']
            full = names.get(cu) or cu.rsplit('/', 1)[-1]
            short = full[len(name) + 1:] if full.startswith(name + ' ') else full
            comps.append(comp(cu, full, short, ing.get('ItemCount', 1), [full + ' Blueprint', full]))
        # 部件順序：warframestat 有的照它的順序（畫面不變），新物品依名稱排（同它的慣例）
        order = {c.get('uniqueName'): i for i, c in enumerate(a.get('components') or [])}
        comps.sort(key=lambda c: (order.get(c['uniqueName'], len(order)), c['name']))
        return {'uniqueName': u, 'name': name, 'type': kind, 'category': category, 'components': comps,
                'marketCost': a.get('marketCost') or 0, 'bpCost': a.get('bpCost') or 0,
                'releaseDate': a.get('releaseDate') or ''}

    frames = [i for i in (item(x, 'Warframe', 'Warframes') for x in ex['Warframes']
                          if x.get('productCategory') == 'Suits') if i]
    weapons = [i for i in (item(x, 'Weapon', WEAPON_CATEGORY[x['productCategory']]) for x in ex['Weapons']
                           if x.get('productCategory') in WEAPON_CATEGORY) if i]
    return frames, weapons


# ---- 輸出 ----

RELIC_TABLES = ['missionRewards', 'transientRewards', 'keyRewards', 'cetusBountyRewards', 'deimosRewards']
ANCHORS = {'frames': 'Excalibur', 'weapons': 'Braton'}
ANCHOR_RELIC = ('Lith', 'A1')
MAX_SHRINK = 0.05


def _is_relic(x):
    return x['itemName'].endswith(' Relic')


def _keep(rewards):
    """只留遺物；沒有遺物的輪次拿掉。回傳 None = 整筆不需要"""
    if isinstance(rewards, list):
        kept = [x for x in rewards if _is_relic(x)]
    else:
        kept = {r: v for r, v in ((r, [x for x in xs if _is_relic(x)]) for r, xs in rewards.items()) if v}
    return kept or None


def relic_tables(drops):
    """relics.js 判斷「遺物從哪裡掉」用的五張表（形狀同 drops.warframestat.us），只留遺物獎勵以縮小檔案"""
    missions = {}
    for planet, nodes in drops['missionRewards'].items():
        for node, m in nodes.items():
            if node.endswith(' (Extra)') or node + ' (Extra)' in nodes:
                # 有 Extra 表的節點整份保留：relics.js 的 steelLocations 用它標出鋼韌之道（Follie 的狩獵沒有遺物）
                missions.setdefault(planet, {})[node] = m
                continue
            kept = _keep(m['rewards'])
            if kept:
                missions.setdefault(planet, {})[node] = dict(m, rewards=kept)
    out = [{'missionRewards': missions}]
    for key in RELIC_TABLES[1:]:
        rows = []
        for t in drops[key]:
            kept = _keep(t['rewards'])
            if kept:
                rows.append(dict(t, rewards=kept))
        out.append({key: rows})
    return out


def _relic_names(d):
    return {(r['tier'], r['relicName']) for r in d['relics']}


def _sourced_relics(d):
    """在掉落表裡出現的遺物（＝可獲取）"""
    names = set()
    for table in d.get('tables', []):
        for rows in table.values():
            nodes = [m for ns in rows.values() for m in ns.values()] if isinstance(rows, dict) else rows
            for m in nodes:
                names.update(x['itemName'] for _, x in _items(m['rewards']) if _is_relic(x))
    return names


def _metrics(d):
    items = d['frames'] + d['weapons']
    return [
        ('遺物', len(_relic_names(d))),
        ('戰甲', len(d['frames'])),
        ('武器', len(d['weapons'])),
        ('有掉落地點的遺物', len(_sourced_relics(d))),
        ('有掉落資料的部件', sum(1 for x in items for c in x.get('components', []) if c.get('drops'))),
        # warframestat 當天掛掉時價格／引入日期會全空
        ('有價格或引入日期的物品', sum(1 for x in items if x.get('marketCost') or x.get('releaseDate'))),
    ]


def check(new, old):
    """產生的資料不合理就停（SystemExit），不寫檔、排程不 commit"""
    if ANCHOR_RELIC not in _relic_names(new):
        raise SystemExit('找不到 %s %s 遺物，官方掉落表可能改版或沒抓完整' % ANCHOR_RELIC)
    for key, name in ANCHORS.items():
        if name not in {x['name'] for x in new[key]}:
            raise SystemExit('找不到 %s，官方資料可能改版或沒抓完整' % name)
    if old:
        for (label, n), (_, o) in zip(_metrics(new), _metrics(old)):
            if n < o * (1 - MAX_SHRINK):
                raise SystemExit('%s數量從 %d 降到 %d，超過 %d%%，先不更新' % (label, o, n, MAX_SHRINK * 100))


def unchanged(new, old):
    """除了更新日期以外都一樣 → 不重寫檔案（排程才不會每天都 commit）"""
    if not old:
        return False
    strip = lambda d: {k: v for k, v in d.items() if k != 'updated'}
    return strip(new) == strip(old)


def _slim(items):
    """只留網頁用得到的欄位"""
    keep_drop = ('location', 'type', 'chance')
    out = []
    for x in items:
        comps = []
        for c in x['components']:
            y = {'uniqueName': c['uniqueName'], 'name': c['name'], 'itemCount': c['itemCount']}
            if 'drops' in c:
                y['drops'] = [{k: d.get(k) for k in keep_drop} for d in c['drops']]
            comps.append(y)
        out.append(dict(x, components=comps))
    return out


def _read_old():
    try:
        text = OUT.read_text(encoding='utf-8')
        return json.loads(text[text.index('{', text.index('WFItemsData')):text.rindex('}') + 1])
    except (OSError, ValueError):
        return None


def main():
    print('下載官方 PublicExport…', file=sys.stderr)
    ex = {k: wfexport.export(k, 'en') for k in ('Warframes', 'Weapons', 'Recipes', 'Resources')}
    tc = {x['uniqueName']: x['name'] for k in ('Warframes', 'Weapons') for x in wfexport.export(k, 'tc')}
    print('下載官方掉落表…', file=sys.stderr)
    drops = droptables.parse(wfexport.get(DROPTABLES).decode('utf-8'))
    print('下載 api.warframestat.us（價格、引入日期、舊物品掉落）…', file=sys.stderr)
    wfstat = []
    for kind in ('warframes', 'weapons'):
        try:
            wfstat += json.loads(wfexport.get(WFSTAT + kind + '?language=en'))
        except Exception as e:  # 第三方掛了也照樣產生，只是少了價格與部分掉落來源
            print('  %s 抓不到（%s），略過' % (kind, e), file=sys.stderr)
    frames, weapons = build_items(ex, drops, wfstat)
    data = {
        'updated': datetime.now(timezone.utc).strftime('%Y-%m-%d'),
        'relics': [{k: r[k] for k in ('tier', 'relicName', 'state', 'rewards')} for r in drops['relics']],
        'tables': relic_tables(drops),
        'frames': _slim(frames),
        'weapons': _slim(weapons),
        'tc': {x['name']: tc[x['uniqueName']] for x in frames + weapons
               if tc.get(x['uniqueName']) and tc[x['uniqueName']] != x['name']},
    }
    old = _read_old()
    check(data, old)
    if unchanged(data, old):
        print('資料沒有變化，不更新檔案', file=sys.stderr)
        return
    body = json.dumps(data, ensure_ascii=False, separators=(',', ':'))
    OUT.write_text(
        '/* 自動產生，請勿手改。重新產生：python scripts/gen_items.py（GitHub Actions 每天跑一次）\n'
        ' * 來源：官方 PublicExport＋官方掉落表；價格、引入日期與舊物品掉落補自 api.warframestat.us。 */\n'
        'window.WFItemsData = ' + body + ';\n', encoding='utf-8', newline='\n')
    print('寫入 %s：遺物 %d、戰甲 %d、武器 %d，%.1f MB' % (
        OUT, len(_relic_names(data)), len(frames), len(weapons), OUT.stat().st_size / 1e6), file=sys.stderr)


if __name__ == '__main__':
    main()