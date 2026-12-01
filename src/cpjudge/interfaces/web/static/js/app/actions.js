import { api } from "../core/api.js";

/** Run / Test / Submit: save first, show the Result tab, call the server, one job at a time. */
export class Actions {
  constructor({ editor, saver, cases, showTab, runView, judgeView, buttons, onJudged }) {
    Object.assign(this, { editor, saver, cases, showTab, runView, judgeView, buttons, onJudged });
    this.busy = false;
  }

  setBusy(busy, active = null) {
    this.busy = busy;
    for (const [name, button] of Object.entries(this.buttons)) {
      button.disabled = busy;
      button.classList.toggle("working", busy && name === active);
    }
  }

  async begin(name) {
    if (this.busy || !this.editor.doc) return false;
    this.setBusy(true, name);
    if (await this.saver.save()) return true;
    this.setBusy(false);
    return false;
  }

  async run() {
    if (!(await this.begin("run"))) return;
    const inputs = this.cases.inputs();
    this.showTab("result");
    try {
      if (!inputs.length) throw new Error("No test cases. Add one in the Testcase tab.");
      this.runView.pending(`Running ${inputs.length} case${inputs.length === 1 ? "" : "s"}…`);
      const r = await api.post("/api/run", { file: this.editor.doc.file, inputs: inputs.map((c) => c.input) });
      this.runView.show(inputs, r.results);
    } catch (e) {
      this.runView.error(e);
    } finally {
      this.setBusy(false);
    }
  }

  test() {
    return this.judge(false);
  }

  submit() {
    return this.judge(true);
  }

  async judge(submit) {
    if (!(await this.begin(submit ? "submit" : "test"))) return;
    this.showTab("result");
    this.judgeView.start(submit);
    try {
      await api.stream("/api/judge", { file: this.editor.doc.file, submit }, (ev) => this.judgeView.event(ev));
    } catch (e) {
      this.judgeView.error(e);
    } finally {
      this.setBusy(false);
      this.onJudged();
    }
  }

  async save() {
    await this.saver.save();
  }
}
