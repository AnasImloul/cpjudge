import { api } from "../core/api.js";

/** Keeps the open problem synced with the judge server (workspaces with `sync = true`): shortly after saves and
 *  after runs. Quiet unless something needs you: a conflict becomes a banner with Keep mine / Use theirs. */
export class CloudSync {
  constructor({ banner }) {
    this.banner = banner;
    this.enabled = false;
    this.timer = null;
    this.lastError = null;
  }

  handle(s) {
    if (!s) return;
    this.enabled = s.enabled;
    if (s.conflicts?.length) {
      this.conflict(s.conflicts[0]);
    } else if (s.error && s.error !== this.lastError) {
      this.banner.show(`Sync skipped: ${s.error}. Your work is saved here and syncs once the server is reachable.`, [], "warn");
    } else if ((s.pulled || []).some((p) => p.startsWith("mytests/"))) {
      this.banner.show("Your tests changed on another device.", [{ label: "Reload", run: () => location.reload() }], "good");
    }
    this.lastError = s.error || null;
  }

  conflict(file) {
    this.banner.show(`${file} also changed on another device. Keep your version, or use theirs?`, [
      { label: "Keep mine", run: () => this.settle(file, "mine") },
      { label: "Use theirs", run: () => this.settle(file, "theirs") },
    ], "warn");
  }

  async settle(file, choice) {
    this.banner.hide();
    try {
      this.handle(await api.post("/api/sync/resolve", { file, choice }));
    } catch (e) {
      this.banner.show(e.message, [], "bad");
    }
  }

  kick(delay = 3000) {
    if (!this.enabled) return;
    clearTimeout(this.timer);
    this.timer = setTimeout(() => this.now(), delay);
  }

  async now() {
    if (!this.enabled) return;
    clearTimeout(this.timer);
    try {
      this.handle(await api.post("/api/sync", {}));
    } catch {
      // The local server is gone or busy; the next change tries again.
    }
  }
}
