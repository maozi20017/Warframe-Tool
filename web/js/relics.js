/* 遺物資料：讀 js/items-data.js（scripts/gen_items.py 從官方 PublicExport＋官方掉落表產生），整理、快取。
 * 資料檔的格式沿用 drops.warframestat.us／api.warframestat.us 的形狀。 */
(function (g) {
  const ITEMS_DATA = 'js/items-data.js';
  // 用來找出「遺物現在從哪裡掉」的幾張掉落表（資料檔 tables 的順序）
  const DROP_TABLES = ['missionRewards', 'transientRewards', 'keyRewards', 'cetusBountyRewards', 'deimosRewards'];
  const WEAPON_CATS = ['Primary', 'Secondary', 'Melee', 'Arch-Gun', 'Arch-Melee'];
  const DROP_KEEP = 12; // 原版部件只留機率最高的幾個掉落地點
  const CACHE_KEY = 'wf.relicdata.v9'; // v9：改讀官方資料產生的 items-data.js；v8：不從遺物掉的 Prime 部件（Galariak／Sagek）改記任務掉落；v7：Follie 的狩獵鋼韌之道掉落地點另外標示
  const CACHE_TTL = 12 * 3600 * 1000;

  const STATES = ['Intact', 'Exceptional', 'Flawless', 'Radiant'];
  const TIER_ORDER = { Lith: 0, Meso: 1, Neo: 2, Axi: 3, Vanguard: 4 };
  const BRONZE = 0, SILVER = 1, GOLD = 2;

  /* 官方資料的 rarity 欄位不可靠（25.33% 也被標成 Uncommon），
   * 改用 Intact 的機率判斷：25.33 = 銅、11 = 銀、2 = 金。 */
  function rarityOf(intactChance) {
    if (intactChance >= 20) return BRONZE;
    if (intactChance >= 5) return SILVER;
    return GOLD;
  }

  /** 掉落表 → { 遺物序號: [[地點, 輪次, 機率, 階段], ...] }（機率高的在前）。有來源 = 目前可獲取 */
  function collectSources(tables, relicIdx) {
    const found = new Map(); // 遺物序號 → Map(去重 key → 來源)
    const walk = (label, rewards) => {
      const each = (rot, item) => {
        const name = item.itemName;
        if (typeof name !== 'string' || !name.endsWith(' Relic')) return;
        const i = relicIdx.get(name.slice(0, -6));
        if (i === undefined) return;
        const row = [label, rot || item.rotation || '', item.chance, item.stage || ''];
        let m = found.get(i);
        if (!m) found.set(i, (m = new Map()));
        m.set(row.join('|'), row);
      };
      if (Array.isArray(rewards)) rewards.forEach((it) => each('', it));
      else for (const rot in rewards) rewards[rot].forEach((it) => each(rot, it));
    };

    DROP_TABLES.forEach((table, k) => {
      const root = tables[k][table];
      if (table === 'missionRewards') {
        for (const planet in root) {
          for (const node in root[planet]) {
            const m = root[planet][node];
            walk(planet + '/' + node + ' (' + m.gameMode + ')', m.rewards);
          }
        }
      } else {
        const labelKey = { transientRewards: 'objectiveName', keyRewards: 'keyName' }[table] || 'bountyLevel';
        root.forEach((x) => walk(x[labelKey], x.rewards));
      }
    });

    const out = {};
    found.forEach((m, i) => {
      out[i] = [...m.values()].sort((a, b) => b[2] - a[2] || a[0].localeCompare(b[0]));
    });
    return out;
  }

  const isRecipe = (c) => c.uniqueName != null && c.uniqueName.includes('/Recipes/');

  /* 掉落表的「節點 (Extra)」是同一個節點的第二份表；api.warframestat.us 的部件掉落把「(Extra)」拿掉，
   * 兩份變成地點一模一樣、只有機率不同。已確認第二份是鋼韌之道的節點列在這裡：
   * Follie 的狩獵（Extra 表給 25 個 Atramentum，官方 Hotfix 42.0.2 寫明鋼韌之道是 25、一般是 15）。
   * 其他「(Extra)」（九重天、Exta、Ropalolyst…）意思不同，不標示。 */
  const STEEL_EXTRA = ['Venus/Vesper Relay'];

  /** 掉落表 → Map('地點|物品|機率' → 加上 (Steel Path) 的地點) */
  function steelLocations(tables) {
    const out = new Map();
    const root = (tables.find((t) => t && t.missionRewards) || {}).missionRewards || {};
    for (const key of STEEL_EXTRA) {
      const [planet, node] = key.split('/');
      const m = root[planet] && root[planet][node + ' (Extra)'];
      if (!m) continue;
      const rewards = Array.isArray(m.rewards) ? { '': m.rewards } : m.rewards;
      for (const rot in rewards) {
        const tail = rot ? ', Rotation ' + rot : '';
        const loc = key + ' (' + m.gameMode + ')';
        rewards[rot].forEach((it) => out.set(loc + tail + '|' + it.itemName + '|' + it.chance, loc + ' (Steel Path)' + tail));
      }
    }
    return out;
  }

  /** 戰甲／武器 → 精簡項目。部件（藍圖）與素材分開；Prime 部件記遺物表裡的全名，原版部件記掉落地點。 */
  function compactItems(frames, weapons, parts, steel) {
    const loc = (d) => steel.get(d.location + '|' + d.type + '|' + d.chance) || d.location;
    const out = [];
    const seen = new Set();
    const add = (x, kind) => {
      if (seen.has(x.name) || !x.components || !x.components.length) return; // 沒有製作資料的（贈品、商店限定等）不列
      seen.add(x.name);
      const prime = / Prime$/.test(x.name);
      const comps = x.components.map((c) => {
        const n = c.itemCount || 1;
        if (!isRecipe(c)) return { name: c.name, n, res: 1 };
        let drops = c.drops || [];
        if (prime) {
          const d = drops.find((e) => parts[e.type]);
          if (d) return { name: c.name, n, full: d.type };
          // 不在任何遺物裡的 Prime 部件（例如佩麗塔叛亂掉落的 Galariak／Sagek Prime）：改記任務掉落地點
          drops = drops.filter((e) => !/ Relic\b/.test(e.location));
          if (!drops.length) return { name: c.name, n };
        }
        const top = drops.slice().sort((a, b) => b.chance - a.chance).slice(0, DROP_KEEP);
        return { name: c.name, n, drops: top.map((d) => [loc(d), d.chance]), total: drops.length };
      });
      out.push({ name: x.name, kind, wt: kind === 'weapon' ? x.category : '', prime, comps, mk: x.marketCost || 0, bp: x.bpCost || 0, rd: (x.introduced && x.introduced.date) || x.releaseDate || '' }); // 商店：白金直購價、藍圖星幣價
    };
    frames.filter((x) => x.type === 'Warframe').forEach((x) => add(x, 'frame'));
    weapons.filter((x) => WEAPON_CATS.includes(x.category) && x.type !== 'Zaw Component').forEach((x) => add(x, 'weapon'));
    return out;
  }

  /** raw = { relics: [...], tables: [任意 JSON...], frames: [...], weapons: [...] } → 精簡資料 */
  function build(raw) {
    const relicIdx = new Map();
    const relics = []; // [名稱, 是否可獲取]
    const parts = {}; // 部件全名 → [[relicIdx, 稀有度, 四種精煉的機率...]]

    for (const r of raw.relics) {
      if (r.tier === 'Requiem') continue;
      const s = STATES.indexOf(r.state);
      if (s < 0) continue;
      const name = r.tier + ' ' + r.relicName;
      let i = relicIdx.get(name);
      if (i === undefined) {
        i = relics.length;
        relicIdx.set(name, i);
        relics.push([name, 0]);
      }
      for (const rw of r.rewards) {
        const list = parts[rw.itemName] || (parts[rw.itemName] = []);
        let e = list.find((x) => x[0] === i);
        if (!e) {
          e = [i, -1, 0, 0, 0, 0];
          list.push(e);
        }
        e[2 + s] = rw.chance;
        if (s === 0) e[1] = rarityOf(rw.chance);
      }
    }

    const src = collectSources(raw.tables, relicIdx);
    relics.forEach((r, i) => {
      r[1] = src[i] ? 1 : 0;
    });

    return { ts: Date.now(), relics, parts, src, items: compactItems(raw.frames, raw.weapons, parts, steelLocations(raw.tables)) };
  }

  /** 插入 <script> 載入資料檔（exe 用 file:// 開，不能 fetch JSON，所以資料做成 .js） */
  function loadScript(src) {
    return new Promise((resolve, reject) => {
      const s = document.createElement('script');
      s.src = src;
      s.onload = resolve;
      s.onerror = () => reject(new Error(src + ' 載入失敗'));
      document.head.appendChild(s);
    });
  }

  /* 資料檔 js/items-data.js 由 scripts/gen_items.py 從官方 PublicExport＋官方掉落表產生（GitHub Actions 每天更新），
   * 只在需要遺物資料時才載入（2 MB），不拖慢首頁。 */
  async function fetchFresh() {
    if (!g.WFItemsData) await loadScript(ITEMS_DATA);
    const d = g.WFItemsData;
    if (!d || !d.relics) throw new Error('遺物資料載入失敗');
    return build({ relics: d.relics, tables: d.tables, frames: d.frames, weapons: d.weapons });
  }

  function readCache() {
    try {
      const c = JSON.parse(localStorage.getItem(CACHE_KEY));
      return c && c.relics && c.parts && c.items && c.src ? c : null;
    } catch (e) {
      return null;
    }
  }

  function writeCache(data) {
    try {
      localStorage.setItem(CACHE_KEY, JSON.stringify(data));
    } catch (e) {
      /* 空間不足或被停用：略過，下次重新抓 */
    }
  }

  /** 回傳 { data, stale }。force=true 略過快取；連不上時退回舊快取（stale=true） */
  async function load(force) {
    const cached = readCache();
    if (!force && cached && Date.now() - cached.ts < CACHE_TTL) return { data: cached, stale: false };
    try {
      const data = await fetchFresh();
      writeCache(data);
      return { data, stale: false };
    } catch (e) {
      if (cached) return { data: cached, stale: true };
      throw e;
    }
  }

  /** 遺物排序：英文字母（A 開頭在前）→ 同字母古紀 Lith → 中紀 → 前紀 → 後紀 → 編號 */
  function compareRelicNames(an, bn) {
    const [ta, ca] = an.split(' ');
    const [tb, cb] = bn.split(' ');
    const tier = (t) => (t in TIER_ORDER ? TIER_ORDER[t] : 9);
    return ca.charAt(0).localeCompare(cb.charAt(0), 'en') ||
      (tier(ta) - tier(tb)) ||
      ((parseInt(ca.slice(1), 10) || 0) - (parseInt(cb.slice(1), 10) || 0));
  }

  /**
   * 整理成可顯示的資料：
   * items  — 戰甲／武器，avail：Prime 要每個部件都至少有一個目前可獲取的遺物（不從遺物掉的部件要有任務掉落）；原版一律視為可獲取
   * relics — 遺物，附上內容物
   */
  function index(data) {
    const items = data.items.map((it) => {
      const parts = it.comps.filter((c) => !c.res);
      const res = it.comps.filter((c) => c.res);
      const avail = !it.prime || (parts.length > 0 && parts.every((c) => (c.full ? sources(data, c.full, 0, true).length > 0 : !!c.drops)));
      return { name: it.name, kind: it.kind, wt: it.wt || '', prime: it.prime, parts, res, avail, mk: it.mk || 0, bp: it.bp || 0, rd: it.rd || '' };
    });
    items.sort((a, b) => a.name.localeCompare(b.name));

    const rewards = data.relics.map(() => []);
    for (const full of Object.keys(data.parts)) {
      for (const e of data.parts[full]) rewards[e[0]].push({ full, rarity: e[1], chance: e.slice(2) });
    }
    const relics = data.relics.map(([name, ok], i) => ({ name, avail: ok === 1, rewards: rewards[i], sources: data.src[i] || [] }));
    relics.sort((a, b) => compareRelicNames(a.name, b.name));

    return { items, byName: new Map(items.map((i) => [i.name, i])), relics, relicByName: new Map(relics.map((r) => [r.name, r])) };
  }

  /** 某個部件的來源遺物：銅→銀→金；同稀有度機率高的在前。 */
  function sources(data, full, refine, onlyAvail) {
    const list = (data.parts[full] || []).map((e) => ({
      name: data.relics[e[0]][0],
      avail: data.relics[e[0]][1] === 1,
      rarity: e[1],
      chance: e[2 + refine],
    }));
    const out = onlyAvail ? list.filter((x) => x.avail) : list;
    return out.sort((a, b) => a.rarity - b.rarity || b.chance - a.chance || compareRelicNames(a.name, b.name));
  }

  g.WFRelics = { STATES, load, build, index, sources };
})(window);
