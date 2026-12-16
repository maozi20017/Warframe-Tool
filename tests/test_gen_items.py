import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'scripts'))

R = '/Lotus/Types/Recipes/'


def exports():
    frames = [
        {'uniqueName': '/Lotus/Powersuits/Brysko/Brysko', 'name': 'Brysko', 'productCategory': 'Suits'},
        {'uniqueName': '/Lotus/Powersuits/Kull/KullPrime', 'name': 'Kull Prime', 'productCategory': 'Suits'},
        {'uniqueName': '/Lotus/Powersuits/Old/Old', 'name': 'Old', 'productCategory': 'Suits'},
        {'uniqueName': '/Lotus/Powersuits/NoRecipe/NoRecipe', 'name': 'NoRecipe', 'productCategory': 'Suits'},
        {'uniqueName': '/Lotus/Powersuits/Archwing/Wing', 'name': '<ARCHWING> Wing', 'productCategory': 'SpaceSuits'},
    ]
    weapons = [
        {'uniqueName': '/Lotus/Weapons/Sent/RainShine', 'name': 'Rain & Shine', 'productCategory': 'Melee'},
        {'uniqueName': '/Lotus/Weapons/Tenno/PrimeGun', 'name': 'Gun Prime', 'productCategory': 'LongGuns'},
        {'uniqueName': '/Lotus/Weapons/Ostron/Melee/ModularMelee01/Tip/TipA', 'name': 'Zaw Tip', 'productCategory': 'Melee'},
        {'uniqueName': '/Lotus/Weapons/Corpus/Pistols/CorpusModularPistol/Vandal/Spectra', 'name': 'Spectra Vandal', 'productCategory': 'Pistols'},
        {'uniqueName': '/Lotus/Weapons/Corpus/HandCannon', 'name': 'Detron', 'productCategory': 'Pistols'},
        {'uniqueName': '/Lotus/Weapons/Tenno/PrimeGala', 'name': 'Gala Prime', 'productCategory': 'Melee'},
    ]
    recipes = [
        {'uniqueName': R + 'Brysko/BryskoBlueprint', 'resultType': '/Lotus/Powersuits/Brysko/Brysko', 'ingredients': [
            {'ItemType': R + 'Brysko/BryskoChassisComponent', 'ItemCount': 1},
            {'ItemType': '/Lotus/Types/Gameplay/Tau/Distillate', 'ItemCount': 10}]},
        {'uniqueName': R + 'Kull/KullPrimeBlueprint', 'resultType': '/Lotus/Powersuits/Kull/KullPrime', 'ingredients': [
            {'ItemType': R + 'Kull/KullPrimeChassisComponent', 'ItemCount': 1}]},
        {'uniqueName': R + 'Old/OldBlueprint', 'resultType': '/Lotus/Powersuits/Old/Old', 'ingredients': [
            {'ItemType': R + 'Old/OldChassisComponent', 'ItemCount': 1}]},
        {'uniqueName': R + 'Weapons/RainShineBlueprint', 'resultType': '/Lotus/Weapons/Sent/RainShine', 'ingredients': [
            {'ItemType': R + 'Weapons/WeaponParts/RainShineLeft', 'ItemCount': 1}]},
        {'uniqueName': R + 'Weapons/GunPrimeBlueprint', 'resultType': '/Lotus/Weapons/Tenno/PrimeGun', 'ingredients': [
            {'ItemType': R + 'Weapons/WeaponParts/GunPrimeBarrel', 'ItemCount': 1}]},
        {'uniqueName': R + 'Zaw/TipBlueprint', 'resultType': '/Lotus/Weapons/Ostron/Melee/ModularMelee01/Tip/TipA', 'ingredients': []},
        {'uniqueName': R + 'Weapons/SpectraVandalBlueprint', 'resultType': '/Lotus/Weapons/Corpus/Pistols/CorpusModularPistol/Vandal/Spectra', 'ingredients': []},
        {'uniqueName': R + 'Weapons/HandcannonBlueprint', 'resultType': '/Lotus/Weapons/Corpus/HandCannon', 'ingredients': [
            {'ItemType': '/Lotus/Types/Items/MiscItems/Circuits', 'ItemCount': 700}]},
        {'uniqueName': R + 'Weapons/DetronBlueprint', 'resultType': '/Lotus/Weapons/Corpus/HandCannon', 'ingredients': [
            {'ItemType': R + 'Weapons/WeaponParts/DetronBarrel', 'ItemCount': 1}]},
        {'uniqueName': R + 'Weapons/GalaPrimeBlueprint', 'resultType': '/Lotus/Weapons/Tenno/PrimeGala', 'ingredients': [
            {'ItemType': R + 'Weapons/WeaponParts/GalaPrimeBlade', 'ItemCount': 1}]},
        {'uniqueName': R + 'Wing/WingBlueprint', 'resultType': '/Lotus/Powersuits/Archwing/Wing', 'ingredients': []},
    ]
    resources = [
        {'uniqueName': R + 'Brysko/BryskoChassisComponent', 'name': 'Brysko Chassis'},
        {'uniqueName': '/Lotus/Types/Gameplay/Tau/Distillate', 'name': 'Chimeric Distillate'},
        {'uniqueName': R + 'Kull/KullPrimeChassisComponent', 'name': 'Kull Prime Chassis'},
        {'uniqueName': R + 'Old/OldChassisComponent', 'name': 'Old Chassis'},
        {'uniqueName': R + 'Weapons/WeaponParts/RainShineLeft', 'name': 'Rain & Shine Left Gauntlet'},
        {'uniqueName': R + 'Weapons/WeaponParts/GunPrimeBarrel', 'name': 'Gun Prime Barrel'},
        {'uniqueName': R + 'Weapons/WeaponParts/DetronBarrel', 'name': 'Detron Barrel'},
        {'uniqueName': R + 'Weapons/WeaponParts/GalaPrimeBlade', 'name': 'Gala Prime Blade'},
        {'uniqueName': '/Lotus/Types/Items/MiscItems/Circuits', 'name': 'Circuits'},
    ]
    return {'Warframes': frames, 'Weapons': weapons, 'Recipes': recipes, 'Resources': resources}


def drops():
    return {
        'relics': [{'tier': 'Axi', 'relicName': 'K1', 'state': 'Intact', 'rewards': [
            {'itemName': 'Kull Prime Chassis Blueprint', 'chance': 11.0},
            {'itemName': 'Kull Prime Blueprint', 'chance': 2.0},
            {'itemName': 'Gun Prime Barrel', 'chance': 25.33}]}],
        'missionRewards': {}, 'keyRewards': [],
        'cetusBountyRewards': [], 'solarisRewards': [], 'deimosRewards': [], 'zarimanRewards': [],
        'entratiLabRewards': [], 'hexRewards': [],
        'tauRewards': [{'bountyLevel': 'Level 55 - 60 Tau Fornax Junkyard Bounty', 'rewards': {'': [
            {'itemName': 'Brysko Chassis Blueprint', 'chance': 13.16, 'stage': 'Final stage'}]}},
            {'bountyLevel': 'Level 65 - 70 Tau Fornax Junkyard Bounty', 'rewards': {'': [
                {'itemName': 'Brysko Chassis Blueprint', 'chance': 13.89, 'stage': 'Final stage'}]}}],
        'transientRewards': [{'objectiveName': 'Perita Rebellion', 'rewards': [{'rotation': 'A', 'itemName': 'Gala Prime Blade', 'chance': 5.71}]}],
        'enemyBlueprints': [{'enemy': 'Some Boss', 'dropChance': 50.0, 'items': [
            {'itemName': 'Rain & Shine Left Gauntlet Blueprint', 'chance': 20.0}]}],
    }


def wfstat():
    return [{'uniqueName': '/Lotus/Powersuits/Old/Old', 'name': 'Old', 'type': 'Warframe', 'marketCost': 225,
             'bpCost': 35000, 'releaseDate': '2013-03-25', 'components': [
                 {'uniqueName': R + 'Old/OldChassisComponent', 'name': 'Chassis', 'itemCount': 1, 'drops': [
                     {'location': 'Cephalon Simaris, Complete Quest', 'type': 'Old Chassis Blueprint', 'chance': 100}]}]}]


def build():
    import gen_items
    frames, weapons = gen_items.build_items(exports(), drops(), wfstat())
    return {x['name']: x for x in frames + weapons}


class ItemsTest(unittest.TestCase):
    def test_new_frame_parts_and_official_drops(self):
        b = build()['Brysko']
        self.assertEqual(b['type'], 'Warframe')
        self.assertEqual([c['name'] for c in b['components']], ['Blueprint', 'Chassis', 'Chimeric Distillate'])
        self.assertEqual(b['components'][2]['itemCount'], 10)
        self.assertEqual(b['components'][1]['drops'], [
            {'location': 'Tau Fornax (Level 55 - 60 Tau Fornax Junkyard Bounty)', 'type': 'Brysko Chassis Blueprint', 'chance': 13.16},
            {'location': 'Tau Fornax (Level 65 - 70 Tau Fornax Junkyard Bounty)', 'type': 'Brysko Chassis Blueprint', 'chance': 13.89}])

    def test_part_name_with_special_chars_and_enemy_drop(self):
        rs = build()['Rain & Shine']
        self.assertEqual(rs['category'], 'Melee')
        left = next(c for c in rs['components'] if c['name'] == 'Left Gauntlet')
        self.assertEqual(left['name'], 'Left Gauntlet')
        self.assertEqual(left['drops'], [{'location': 'Some Boss', 'type': 'Rain & Shine Left Gauntlet Blueprint', 'chance': 10.0}])

    def test_prime_parts_point_to_relic_names(self):
        b = build()
        self.assertEqual([d['type'] for c in b['Kull Prime']['components'] for d in c['drops']],
                         ['Kull Prime Blueprint', 'Kull Prime Chassis Blueprint'])
        barrel = next(c for c in b['Gun Prime']['components'] if c['name'] == 'Barrel')
        self.assertEqual(barrel['drops'][0]['type'], 'Gun Prime Barrel')

    def test_wfstat_name_drops_and_prices_reused(self):
        old = build()['Old']
        chassis = next(c for c in old['components'] if c['name'] == 'Chassis')
        self.assertEqual(chassis['drops'][0]['location'], 'Cephalon Simaris, Complete Quest')
        self.assertEqual((old['marketCost'], old['bpCost'], old['releaseDate']), (225, 35000, '2013-03-25'))

    def test_modular_word_in_path_not_excluded(self):
        self.assertIn('Spectra Vandal', build())

    def test_multiple_recipes_prefers_parts(self):
        self.assertEqual([c['name'] for c in build()['Detron']['components']], ['Barrel', 'Blueprint'])

    def test_prime_without_relic_uses_drops(self):
        blade = next(c for c in build()['Gala Prime']['components'] if c['name'] == 'Blade')
        self.assertEqual(blade['drops'], [{'location': 'Perita Rebellion, Rotation A', 'type': 'Gala Prime Blade', 'chance': 5.71}])

    def test_excluded(self):
        b = build()
        for n in ('NoRecipe', 'Zaw Tip', '<ARCHWING> Wing', 'Wing'):
            self.assertNotIn(n, b)


def data(relics=('Lith A1', 'Axi B2'), frames=('Excalibur', 'Ash'), weapons=('Braton', 'Lato')):
    return {
        'relics': [{'tier': n.split()[0], 'relicName': n.split()[1], 'state': 'Intact', 'rewards': []} for n in relics],
        'frames': [{'name': n} for n in frames],
        'weapons': [{'name': n} for n in weapons],
    }


class CheckTest(unittest.TestCase):
    def test_ok(self):
        import gen_items
        gen_items.check(data(), data())
        gen_items.check(data(), None)  # 第一次產生：沒有舊檔

    def test_shrunk_too_much(self):
        import gen_items
        old = data(weapons=['Braton'] + ['W%d' % i for i in range(99)])
        with self.assertRaises(SystemExit):
            gen_items.check(data(weapons=['Braton'] + ['W%d' % i for i in range(90)]), old)

    def full(self, priced=100, sourced=20, dropped=100):
        d = data(frames=['Excalibur'] + ['F%d' % i for i in range(99)])
        for i, f in enumerate(d['frames']):
            f['releaseDate'] = '2020-01-01' if i < priced else ''
            f['components'] = [{'name': 'Chassis', 'drops': [{'location': 'x'}] if i < dropped else []}]
        d['tables'] = [{'missionRewards': {'Earth': {'N': {'gameMode': 'Defense', 'rewards': [
            {'itemName': 'Lith X%d Relic' % i, 'chance': 1.0} for i in range(sourced)]}}}}]
        return d

    def test_wfstat_fields_vanished(self):
        """warframestat 當天掛掉：價格與引入日期全空 → 不更新（不然正式網站會少價格、少 Simaris 來源）"""
        import gen_items
        with self.assertRaises(SystemExit):
            gen_items.check(self.full(priced=0), self.full())

    def test_relic_sources_vanished(self):
        """官方任務表改版解析不到：遺物全變成無法獲取 → 不更新"""
        import gen_items
        with self.assertRaises(SystemExit):
            gen_items.check(self.full(sourced=0), self.full())

    def test_part_drops_vanished(self):
        import gen_items
        with self.assertRaises(SystemExit):
            gen_items.check(self.full(dropped=50), self.full())
        gen_items.check(self.full(), self.full())

    def test_missing_anchor(self):
        import gen_items
        for bad in (data(frames=['Ash']), data(weapons=['Lato']), data(relics=['Axi B2'])):
            with self.assertRaises(SystemExit):
                gen_items.check(bad, None)


class SteelExtraTest(unittest.TestCase):
    """Follie 的狩獵沒有遺物，但 relics.js 的 steelLocations 要靠「節點 (Extra)」表標出鋼韌之道"""

    def follie(self):
        d = drops()
        table = lambda c: {'gameMode': "Follie's Hunt", 'rewards': {'A': [{'itemName': 'Follie Chassis Blueprint', 'chance': c}]}}
        d['missionRewards'] = {'Venus': {'Vesper Relay': table(5.0), 'Vesper Relay (Extra)': table(6.0)}}
        return d

    def test_relic_tables_keep_extra_and_base_nodes(self):
        import gen_items
        venus = gen_items.relic_tables(self.follie())[0]['missionRewards']['Venus']
        self.assertEqual(venus['Vesper Relay (Extra)']['rewards']['A'][0]['chance'], 6.0)
        self.assertEqual(venus['Vesper Relay']['rewards']['A'][0]['chance'], 5.0)

    def test_official_drops_use_base_location_for_both_tables(self):
        """同 warframestat：地點不帶 (Extra)、兩筆機率都留，relics.js 再把 Extra 那筆標成鋼韌之道"""
        import gen_items
        got = sorted(gen_items.drop_index(self.follie())['Follie Chassis Blueprint'].items())
        loc = "Venus/Vesper Relay (Follie's Hunt), Rotation A"
        self.assertEqual(got, [((loc, False), 5.0), ((loc, True), 6.0)])


class UnchangedTest(unittest.TestCase):
    def test_only_date_differs_counts_as_unchanged(self):
        import gen_items
        old = dict(data(), updated='2026-12-15')
        self.assertTrue(gen_items.unchanged(dict(data(), updated='2026-12-16'), old))
        self.assertFalse(gen_items.unchanged(dict(data(frames=['Excalibur', 'Brysko']), updated='2026-12-16'), old))
        self.assertFalse(gen_items.unchanged(dict(data(), updated='2026-12-16'), None))


class RelicTablesTest(unittest.TestCase):
    def test_only_relic_rewards_kept(self):
        import gen_items
        d = drops()
        d['missionRewards'] = {'Mercury': {'Lares': {'gameMode': 'Defense', 'rewards': {
            'A': [{'itemName': '100 Endo', 'chance': 50.0}], 'B': [{'itemName': 'Lith S1 Relic', 'chance': 5.0}]}}}}
        d['cetusBountyRewards'] = [{'bountyLevel': 'L', 'rewards': {'A': [{'itemName': 'Redirection', 'chance': 20.0, 'stage': 'Stage 1'}]}}]
        t = gen_items.relic_tables(d)
        self.assertEqual([list(x) for x in t], [['missionRewards'], ['transientRewards'], ['keyRewards'],
                                                ['cetusBountyRewards'], ['deimosRewards']])
        self.assertEqual(t[0]['missionRewards']['Mercury']['Lares']['rewards'], {'B': [{'itemName': 'Lith S1 Relic', 'chance': 5.0}]})
        self.assertEqual(t[3]['cetusBountyRewards'], [])
        self.assertEqual(t[1]['transientRewards'], [])


if __name__ == '__main__':
    unittest.main()
