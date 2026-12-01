/** The private half of a published problem: expected outputs and the reference solution. Stored gzipped in R2,
 *  never sent to clients except one failing test's expected output and, after a solve, the reference. */
import { HttpError } from "./http";

export interface Private {
  expected: Record<string, string>;
  ref: { file: string; code: string };
}

export const bundleKey = (slug: string, version: number) => `bundles/${slug}/${version}.tar.gz`;
export const privateKey = (slug: string, version: number) => `private/${slug}/${version}.json.gz`;
export const authorKey = (slug: string, version: number) => `author/${slug}/${version}.tar.gz`;

export async function loadPrivate(env: Env, slug: string, version: number): Promise<Private> {
  const obj = await env.PACKS.get(privateKey(slug, version));
  if (!obj) throw new HttpError(500, `missing private data for ${slug} v${version}`);
  return new Response(obj.body.pipeThrough(new DecompressionStream("gzip"))).json();
}
