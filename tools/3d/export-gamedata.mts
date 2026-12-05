// Exports the 2D game's data (people, quests, places, memories, messages) to
// public/3d/gamedata.json so the 3D version uses the same story content.
// Run: node --experimental-strip-types --import ./tools/3d/ts-resolve.mjs tools/3d/export-gamedata.mts
import { writeFileSync } from "node:fs";
import { NPCS, PLAYER } from "../../src/game/data/npcs.ts";
import { QUESTS } from "../../src/game/data/quests.ts";
import * as LOC from "../../src/game/data/locations.ts";
import * as MEM from "../../src/game/data/memories.ts";
import * as MSG from "../../src/game/data/messages.ts";
import * as REL from "../../src/game/data/relationships.ts";

const strip = (o: any) => JSON.parse(JSON.stringify(o, (k, v) => (k === "city" || typeof v === "function" ? undefined : v)));
const pick = (mod: any) => Object.fromEntries(Object.entries(mod).filter(([, v]) => typeof v !== "function").map(([k, v]) => [k, strip(v)]));
const out = { player: strip(PLAYER), npcs: strip(NPCS), quests: strip(QUESTS), locations: pick(LOC), memories: pick(MEM), messages: pick(MSG), relationships: pick(REL) };
writeFileSync("public/3d/gamedata.json", JSON.stringify(out));
console.log("npcs", out.npcs.length, "quests", out.quests.length, "location exports", Object.keys(out.locations));
