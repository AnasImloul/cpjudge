import { api } from "../core/api.js";

/** Polls the server: refreshes the timer and notices edits made outside the browser (nvim, etc.). */
export class Watcher {
  constructor({ editor, saver, onTimer, onExternalChange, onError, onRecover }) {
    Object.assign(this, { editor, saver, onTimer, onExternalChange, onError, onRecover });
    this.inFlight = false;
    this.failing = false;
  }

  start(intervalMs = 2000) {
    setInterval(() => this.tick(), intervalMs);
  }

  async tick() {
    if (this.inFlight || this.saver.pending) return;
    this.inFlight = true;
    const doc = this.editor.doc;
    try {
      const r = await api.get("/api/poll", doc ? { file: doc.file } : undefined);
      if (this.failing) {
        this.failing = false;
        this.onRecover();
      }
      this.onTimer(r.timer);
      const changed = doc && r.mtime && r.mtime !== doc.mtime;
      if (changed && !this.saver.pending && this.editor.doc === doc) await this.onExternalChange(doc);
    } catch (e) {
      if (!this.failing) this.onError(e);
      this.failing = true;
    } finally {
      this.inFlight = false;
    }
  }
}
