"""產生 web/js/items-data.js（遺物、取得方式頁籤的資料）。只用 Python 標準函式庫。

用法：python scripts/gen_items.py

資料來源：
- 戰甲／武器清單、配方部件、名稱（中英文）：Warframe 官方 PublicExport
- 遺物內容、任務／賞金／敵人掉落：官方掉落表 https://www.warframe.com/droptables
- 白金直購價、藍圖星幣價、引入日期，以及舊物品的部件掉落（含官方掉落表沒有的來源，例如 Simaris 任務獎勵）：
  api.warframestat.us，同一個 uniqueName 有資料才用；新物品沒有的部件掉落改從官方掉落表產生。
GitHub Actions 每天跑一次（.github/workflows/update-data.yml）。
"""
import re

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
    """物品名稱 → {地點: 機率}（同一地點多個階段取最高）"""
    idx = {}

    def add(name, loc, chance):
        m = idx.setdefault(name, {})
        m[loc] = max(round(chance, 2), m.get(loc, 0))

    for planet, nodes in drops['missionRewards'].items():
        for node, m in nodes.items():
            for r, x in _items(m['rewards']):
                add(x['itemName'], '%s/%s (%s)%s' % (planet, node, m['gameMode'], _rot(r)), x['chance'])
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
                return [{'location': loc, 'type': n, 'chance': c} for loc, c in where[n].items()]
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
