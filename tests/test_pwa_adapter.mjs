import test from "node:test";
import assert from "node:assert/strict";
import zlib from "node:zlib";
import { createRequire } from "node:module";

const require = createRequire(import.meta.url);
const { core } = require("../frontend/storage-adapter.js");

function crc32(buf) {
  let crc = 0xffffffff;
  for (let i = 0; i < buf.length; i++) {
    crc ^= buf[i];
    for (let j = 0; j < 8; j++) {
      crc = (crc >>> 1) ^ (crc & 1 ? 0xedb88320 : 0);
    }
  }
  return (crc ^ 0xffffffff) >>> 0;
}

function buildZip(entries) {
  // entries: [{ name, data: Buffer, method: 0 | 8 }]
  const localParts = [];
  const cdParts = [];
  let offset = 0;

  for (const e of entries) {
    const nameBuf = Buffer.from(e.name, "utf8");
    const raw = Buffer.isBuffer(e.data) ? e.data : Buffer.from(e.data, "utf8");
    const method = e.method ?? 8;
    const comp = method === 8 ? zlib.deflateRawSync(raw) : raw;
    const crc = crc32(raw);

    const lh = Buffer.alloc(30);
    lh.writeUInt32LE(0x04034b50, 0);
    lh.writeUInt16LE(20, 4);
    lh.writeUInt16LE(0, 6);
    lh.writeUInt16LE(method, 8);
    lh.writeUInt16LE(0, 10);
    lh.writeUInt16LE(0, 12);
    lh.writeUInt32LE(crc, 14);
    lh.writeUInt32LE(comp.length, 18);
    lh.writeUInt32LE(raw.length, 22);
    lh.writeUInt16LE(nameBuf.length, 26);
    lh.writeUInt16LE(0, 28);
    localParts.push(lh, nameBuf, comp);

    const ch = Buffer.alloc(46);
    ch.writeUInt32LE(0x02014b50, 0);
    ch.writeUInt16LE(20, 4);
    ch.writeUInt16LE(20, 6);
    ch.writeUInt16LE(0, 8);
    ch.writeUInt16LE(method, 10);
    ch.writeUInt16LE(0, 12);
    ch.writeUInt16LE(0, 14);
    ch.writeUInt32LE(crc, 16);
    ch.writeUInt32LE(comp.length, 20);
    ch.writeUInt32LE(raw.length, 24);
    ch.writeUInt16LE(nameBuf.length, 28);
    ch.writeUInt16LE(0, 30);
    ch.writeUInt16LE(0, 32);
    ch.writeUInt16LE(0, 34);
    ch.writeUInt16LE(0, 36);
    ch.writeUInt32LE(0, 38);
    ch.writeUInt32LE(offset, 42);
    cdParts.push(ch, nameBuf);

    offset += lh.length + nameBuf.length + comp.length;
  }

  const cdSize = cdParts.reduce((s, b) => s + b.length, 0);
  const eocd = Buffer.alloc(22);
  eocd.writeUInt32LE(0x06054b50, 0);
  eocd.writeUInt16LE(0, 4);
  eocd.writeUInt16LE(0, 6);
  eocd.writeUInt16LE(entries.length, 8);
  eocd.writeUInt16LE(entries.length, 10);
  eocd.writeUInt32LE(cdSize, 12);
  eocd.writeUInt32LE(offset, 16);
  eocd.writeUInt16LE(0, 20);

  return Buffer.concat([...localParts, ...cdParts, eocd]);
}

test("fixMetaMojibake decodes Arabic UTF-8 mojibake from Meta JSON exports", () => {
  const arabic = "أفضل فطار في دهب";
  const mojibake = Buffer.from(arabic, "utf8").toString("latin1");
  assert.equal(core.fixMetaMojibake(mojibake), arabic);
  assert.equal(core.fixMetaMojibake(arabic), arabic);
});

test("canonicalizeUrl strips tracking params and normalizes hosts", () => {
  assert.equal(
    core.canonicalizeUrl("https://m.instagram.com/reel/ABC123/?igsh=xyz&utm_source=ig_web_copy_link"),
    "https://www.instagram.com/reel/ABC123/"
  );
  assert.equal(
    core.canonicalizeUrl("https://youtu.be/dQw4w9WgXcQ?si=secret"),
    "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
  );
  assert.equal(
    core.canonicalizeUrl("https://www.facebook.com/watch?v=12345&fbclid=abc&utm_medium=social"),
    "https://www.facebook.com/watch?v=12345"
  );
});

test("extractEntitiesForItem extracts maps URLs, location markers, and repo links", () => {
  const item = {
    id: 1,
    platform: "instagram",
    url: "https://www.instagram.com/reel/demo/",
    owner_username: "creator",
    caption: "Check https://github.com/remotion-dev/remotion and https://www.npmjs.com/package/zod and https://maps.app.goo.gl/xyz 📍 Cairo Cafe, Zamalek",
    transcript: "Also https://pypi.org/project/fastapi/",
  };
  const ents = core.extractEntitiesForItem(item);
  const names = ents.map((e) => e.name);
  assert.ok(names.includes("remotion-dev/remotion"));
  assert.ok(names.includes("zod"));
  assert.ok(names.includes("fastapi"));
  assert.ok(ents.some((e) => e.entity_type === "place" && e.name.includes("Cairo Cafe")));
  assert.ok(ents.some((e) => e.entity_type === "place" && e.maps_url.includes("maps.app.goo.gl")));
});

test("deepSearch matches Arabic and English queries via bilingual synonyms", () => {
  const items = [
    {
      id: 1,
      platform: "instagram",
      category: "المطاعم والكافيهات والطبخ",
      title: "Dahab Morning",
      summary: "Top breakfast spots in Dahab by the sea",
      caption: "Great brunch",
      transcript: "أفضل فطار في دهب عند البحر",
    },
    {
      id: 2,
      platform: "instagram",
      category: "الذكاء الاصطناعي والوكلاء والأتمتة",
      title: "Motion Code",
      summary: "Automated video editing using Remotion",
      caption: "",
      transcript: "Using Remotion for motion graphics",
    },
  ];
  const r1 = core.deepSearch(items, [], new Map(), "فطور breakfast دهب");
  assert.equal(r1.items.length, 1);
  assert.equal(r1.items[0].id, 1);

  const r2 = core.deepSearch(items, [], new Map(), "أدوات الموشن جرافيك");
  assert.equal(r2.items.length, 1);
  assert.equal(r2.items[0].id, 2);
});

test("readZipEntriesSafe reads Stored and Deflate entries and filters selectively", async () => {
  const zipBuf = buildZip([
    { name: "your_instagram_activity/saved/saved_posts.json", data: '{"saved_saved_media":[]}', method: 8 },
    { name: "notes/readme.txt", data: "hello stored", method: 0 },
    { name: "media/huge_skip.mp4", data: "binary-content-ignored", method: 0 },
  ]);
  const { namelist, entries } = await core.readZipEntriesSafe(zipBuf, (name) => name.endsWith(".json") || name.endsWith(".txt"));
  assert.equal(namelist.length, 3);
  assert.equal(entries.size, 2);
  assert.equal(entries.has("media/huge_skip.mp4"), false);
  const dec = new TextDecoder("utf-8");
  assert.equal(dec.decode(entries.get("your_instagram_activity/saved/saved_posts.json")), '{"saved_saved_media":[]}');
  assert.equal(dec.decode(entries.get("notes/readme.txt")), "hello stored");
});

test("readZipEntriesSafe rejects path traversal entries", async () => {
  const evilZip = buildZip([{ name: "../../evil.txt", data: "boom", method: 0 }]);
  await assert.rejects(() => core.readZipEntriesSafe(evilZip, () => true), /path traversal/i);
});

test("parsers handle Instagram JSON, Facebook JSON, YouTube CSV, and Raff Backup detection", () => {
  const igItems = core.parseInstagramJson({
    saved_saved_media: [
      {
        title: Buffer.from("حساب تجريبي", "utf8").toString("latin1"),
        string_map_data: { "Saved on": { href: "https://www.instagram.com/reel/abc/", timestamp: 1700000000 } },
      },
    ],
  });
  assert.equal(igItems.length, 1);
  assert.equal(igItems[0].owner_name, "حساب تجريبي");

  const fbItems = core.parseFacebookJson({
    saves_and_collections: [
      {
        timestamp: 1700000100,
        label_values: [
          { label: "Title", value: "Saved FB Post" },
          { label: "URL", value: "https://www.facebook.com/watch?v=999" },
        ],
      },
    ],
  });
  assert.equal(fbItems.length, 1);
  assert.equal(fbItems[0].platform, "facebook");
  assert.equal(fbItems[0].item_type, "Video");

  const ytItems = core.parseYoutubeCsv(
    'Video ID,Title,Channel,Playlist Video Creation Timestamp\ndQw4w9WgXcQ,"Hello, World",DemoCh,2026-01-01\n'
  );
  assert.equal(ytItems.length, 1);
  assert.equal(ytItems[0].title, "Hello, World");
  assert.equal(ytItems[0].platform, "youtube");

  assert.equal(core.isRaffBackupJson({ items: [], extracted_entities: [], todos: [] }), true);
  assert.equal(core.isRaffBackupJson({ items: [], saved_music: [] }), false);
});
