import { api } from "../core/api.js";

/** Autosaves the editor to solution.<ext>, refusing to clobber a file changed on disk. */
export class Saver {
  constructor(editor, { onState, onConflict, onError, onSaved = () => {} }) {
    this.editor = editor;
    this.onSaved = onSaved;
    this.onState = onState;
    this.onConflict = onConflict;
    this.onError = onError;
    this.dirty = false;
    this.pending = null;
    this.timer = null;
    editor.onChange(() => this.changed());
  }

  changed() {
    this.dirty = true;
    this.onState("Unsaved");
    clearTimeout(this.timer);
    this.timer = setTimeout(() => this.save(), 600);
  }

  /** Save now. Resolves true when the editor content is on disk. */
  async save(force = false) {
    clearTimeout(this.timer);
    while (this.pending) await this.pending;
    const doc = this.editor.doc;
    if (!doc || (!this.dirty && !force)) return !this.dirty;
    this.dirty = false;
    this.onState("Saving…");
    this.pending = this.write(doc, this.editor.value(), force);
    try {
      return await this.pending;
    } finally {
      this.pending = null;
    }
  }

  async write(doc, code, force) {
    try {
      const r = await api.post("/api/solution", { file: doc.file, code, base: doc.mtime, force });
      if (r.conflict) {
        this.dirty = true;
        this.onState("Not saved");
        this.onConflict(doc);
        return false;
      }
      doc.mtime = r.mtime;
      doc.function = r.function;
      this.onSaved(doc);
      this.onState(this.dirty ? "Unsaved" : "Saved");
      return !this.dirty;
    } catch (e) {
      this.dirty = true;
      this.onState("Save failed");
      this.onError(e);
      return false;
    }
  }

  /** Mark the editor as matching the file on disk (after loading it). */
  synced() {
    clearTimeout(this.timer);
    this.dirty = false;
    this.onState("Saved");
  }
}
