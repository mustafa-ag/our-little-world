// Lets Node resolve the game's extensionless TypeScript imports (e.g. "../palette").
import { register } from "node:module";
register("data:text/javascript," + encodeURIComponent(`
export async function resolve(spec, ctx, next) {
  try { return await next(spec, ctx); }
  catch (e) {
    if (spec.startsWith(".") && !/\\.[a-z]+$/.test(spec)) { for (const ext of [".ts", "/index.ts"]) { try { return await next(spec + ext, ctx); } catch {} } }
    throw e;
  }
}`));
