const test = require('node:test');
const assert = require('node:assert/strict');
const { load } = require('./load');

const I = load(['names.js', 'research.js', 'i18n.js']).WFI18n;

test('扎日曼等任務類型用官方繁中譯名', () => {
  assert.equal(I.modeName('Void Flood'), '虛空洪潮');
  assert.equal(I.modeName('Void Cascade'), '虛空連崩');
  assert.equal(I.modeName('Void Armageddon'), '虛空決戰');
  assert.equal(I.modeName('Alchemy'), '元素轉換');
  assert.equal(I.modeName('Assault'), '強襲');
});

test('Loid 賦能組合包的取得方式', () => {
  assert.equal(I.source('Loid Arcane Collection: Cavia'), 'Loid 賦能組合包：參研者（200 虛光塵，每包 3 個）');
  assert.equal(I.source('Loid Arcane Collection: Duviri'), 'Loid 賦能組合包：渡域（200 虛光塵，每包 3 個）');
  assert.equal(I.source('Loid Arcane Collection: Necralisk'), 'Loid 賦能組合包：Necralisk（200 虛光塵，每包 3 個）');
});

test('戰雄敵人名稱', () => {
  assert.equal(I.source('Thrax Centurion'), '戰雄百夫長');
  assert.equal(I.source('Thrax Legatus'), '戰雄司令長');
});

test('焚市（Tau Fornax）的地點、模式、賞金用官方譯名', () => {
  assert.equal(I.source('Tau Fornax (Level  55 - 60 Tau Fornax Junkyard Bounty)'), '焚市 長老鏽苑賞金 55–60 級');
  assert.equal(I.source('Tau Fornax (Level  85 - 90 Tau Fornax Casino Bounty)'), '焚市 末花貴賓室賞金 85–90 級');
  assert.equal(I.source('Tau Fornax (Level  75 - 80 Tau Fornax Docks Bounty)'), '焚市 生成場 90-BF 賞金 75–80 級');
  assert.equal(I.source('Fornax/Assassination (Assassination)'), '焚市/刺殺（刺殺）');
  assert.equal(I.source('Fornax/Elder Rustgarden To Lastbloom Lounge (Racket)'), '焚市/長老鏽苑 → 末花貴賓室（追討）');
  assert.equal(I.source('Fornax/Lastbloom Lounge To Manifold 90-Bf (Void Cascade) (Void Cascade), Rotation C'),
    '焚市/末花貴賓室 → 生成場 90-BF（虛空連崩），輪次 C');
  assert.equal(I.source('Fornax/Manifold 90-Bf To Lastbloom Lounge (Mayhem)'), '焚市/生成場 90-BF → 末花貴賓室（搗毀）');
});

test('新物品的繁中名稱：names.js 沒有時用 items-data.js 的官方譯名', () => {
  const w = load(['names.js', 'research.js', 'i18n.js']);
  w.WFItemsData = { tc: { Vondar: '萬達' } };
  assert.equal(w.WFI18n.name('Vondar'), '萬達');
  assert.equal(w.WFI18n.name('Brysko'), 'Brysko');
});

test('焚市、佩麗塔的裂縫節點與任務類型', () => {
  assert.equal(I.solNode('Survival (Fornax)'), '焚市/生存');
  assert.equal(I.solNode('Racket (Fornax)'), '焚市/追討');
  assert.equal(I.solNode('Coral (Perita)'), '佩麗塔/珊瑚');
  assert.equal(I.solNode('Basalt (Perita)'), '佩麗塔/玄武岩');
  assert.equal(I.modeName('Convoy'), '護送');
});

test('tier names', () => {
  assert.equal(I.tier('Requiem'), '鎮魂');
  assert.equal(I.tier('Omnia'), '全能');
  assert.equal(I.tier('Axi'), '後紀');
});

test('fissure mission types', () => {
  assert.equal(I.modeName('Extermination'), '殲滅');
  assert.equal(I.modeName('Volatile'), '爆發');
  assert.equal(I.modeName('Survival'), '生存');
  assert.equal(I.modeName('Nonexistent'), 'Nonexistent');
});

test('solNode', () => {
  assert.equal(I.solNode('Hieracon (Pluto)'), '冥王星/Hieracon');
  assert.match(I.solNode('Sover Strait (Earth Proxima)'), /^地球毗鄰星區\//);
  assert.equal(I.solNode('Calabash (Veil Proxima)'), '面紗毗鄰星區/Calabash');
  assert.match(I.solNode('Stribog (Void)'), /\/Stribog$/);
  assert.equal(I.solNode('no parens'), 'no parens');
});

test('faction', () => {
  assert.equal(I.faction('The Murmur'), '喃喃者');
  assert.equal(I.faction('Grineer'), 'Grineer');
});

test('relic still uses tier names', () => {
  assert.equal(I.relic('Lith A1'), '古紀 A1');
});

test('solNode marks railjack nodes as Proxima (API omits "Proxima", case differs)', () => {
  assert.equal(I.solNode('Iota Temple (Earth)'), '地球毗鄰星區/Iota Temple');
  assert.match(I.solNode('Nu-gua Mines (Neptune)'), /^海王星毗鄰星區\//);
  assert.equal(I.solNode('R-9 Cloud (Veil)'), '面紗毗鄰星區/R-9 Cloud');
  assert.equal(I.solNode('Titan (Saturn)').startsWith('土星/'), true);
});

test('invasion reward names', () => {
  assert.equal(I.name('Orokin Reactor'), 'Orokin 反應爐');
  assert.equal(I.name('Orokin Reactor Blueprint'), 'Orokin 反應爐 藍圖');
  assert.equal(I.name('Orokin Catalyst Blueprint'), 'Orokin 催化劑 藍圖');
  assert.equal(I.name('Exilus Adapter Blueprint'), '特殊功能槽連接器 藍圖');
  assert.equal(I.name('Mutalist Alad V Nav Coordinate'), '異融 Alad V 導航座標');
});

test('渡域無盡鋼韌之道的節點（掉落表寫成「Endless: Tier 1 (Hard)」）也翻成中文，模式是鋼韌之道', () => {
  assert.deepEqual({ ...I.mission('Duviri/Endless: Tier 1 (Hard) (Hard)') }, { where: '渡域/無盡：第 1 階', mode: '鋼韌之道' });
  assert.deepEqual({ ...I.mission('Duviri/Endless: Repeated Rewards (Hard) (Hard)') }, { where: '渡域/無盡：重複獎勵', mode: '鋼韌之道' });
  assert.deepEqual({ ...I.mission('Duviri/Endless: Tier 1 (Normal)') }, { where: '渡域/無盡：第 1 階', mode: '一般' });
});
