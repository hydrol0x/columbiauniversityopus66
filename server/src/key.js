// The lock of a server for trying a version (wrangler.try.toml): with TRY or TRY_KEY set, whoever does not bring the key gets nothing at all. The live server has neither and never asks.
// TRY without a key, or with a short one, lets nobody in: a key that was forgotten must not leave the door open.
import { createHash, timingSafeEqual } from "node:crypto";
const sum = s => createHash("sha256").update(s).digest();
export const locked = env => !!(env.TRY || env.TRY_KEY);
export const fits = (env, given) => { if (!locked(env)) return true; const key = env.TRY_KEY || "", same = timingSafeEqual(sum(typeof given === "string" ? given : ""), sum(key)); return same && key.length >= 20; };
