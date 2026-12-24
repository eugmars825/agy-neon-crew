import fs from "node:fs"; import path from "node:path"; import { fileURLToPath } from "node:url";
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const out = path.join(root, "public", "media");
fs.rmSync(out, { recursive: true, force: true }); fs.mkdirSync(out, { recursive: true });
for (const n of ["icon.png", "preview.png"]) fs.copyFileSync(path.join(root, "..", "assets", n), path.join(out, n));
console.log("Synced NeonCrew assets");
