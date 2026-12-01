import { api } from "../core/api.js";

/** Keeps the editor and solution.<ext> on disk in agreement: reloads outside edits, resolves conflicts. */
export class FileSync {
  constructor({ editor, saver, banner, setSaveState }) {
    Object.assign(this, { editor, saver, banner, setSaveState });
  }

  async load(doc) {
    const disk = await api.get("/api/solution", { file: doc.file });
    this.editor.replace(disk.code);
    doc.mtime = disk.mtime;
    this.saver.synced();
  }

  async externalChange(doc) {
    const disk = await api.get("/api/solution", { file: doc.file });
    if (disk.code === this.editor.value()) {
      doc.mtime = disk.mtime;
    } else if (!this.saver.dirty) {
      this.editor.replace(disk.code);
      doc.mtime = disk.mtime;
      this.saver.synced();
      this.setSaveState("Reloaded from disk");
    } else {
      this.conflict(doc);
    }
  }

  conflict(doc) {
    this.banner.show(`${doc.file} was changed outside the browser, and you have unsaved edits.`, [
      { label: "Load the file from disk", run: async () => { this.banner.hide(); await this.load(doc); } },
      { label: "Keep my version", run: async () => { this.banner.hide(); await this.saver.save(true); } },
    ]);
  }

  connectionError(err) {
    const msg = err.kind === "auth"
      ? "This page's session has expired. Open the link that `judge web` printed (or restart it)."
      : "Lost connection to the judge server. Is `judge web` still running?";
    this.banner.show(msg, [], "bad");
  }
}
