import { api } from "../core/api.js";
import { $ } from "../core/dom.js";
import { CodeEditor } from "../editor/monaco.js";
import { Saver } from "../editor/saver.js";
import { Watcher } from "../editor/watcher.js";
import { emptyResult } from "../panels/empty.js";
import { setInputSpec } from "../panels/input-view.js";
import { JudgeResults } from "../panels/judge-results.js";
import { ReferencePanel } from "../panels/reference.js";
import { RunResults } from "../panels/run-results.js";
import { renderStatement } from "../panels/statement.js";
import { TestcasePanel } from "../panels/testcases.js";
import { renderHeader, setupLanguagePicker } from "../ui/header.js";
import { setupSplitters, setupTabs } from "../ui/layout.js";
import { setupCodeReset } from "../ui/code-reset.js";
import { setupShorthands } from "../ui/shorthands.js";
import { bindShortcuts, keyHints, shortcutTitle } from "../ui/shortcuts.js";
import { TimerWidget } from "../ui/timer.js";
import { Actions } from "./actions.js";
import { CloudSync } from "./cloud-sync.js";
import { FileSync } from "./sync.js";

const SAVE_STATES = { Saved: "saved", "Saving…": "saving", Unsaved: "unsaved", "Not saved": "failed", "Save failed": "failed", "Reloaded from disk": "reloaded" };

function helpers(banner) {
  const saveState = $("#save-state");
  return {
    setSaveState: (text) => { saveState.textContent = text; saveState.dataset.state = SAVE_STATES[text] || "saved"; },
    reportError: (e) => banner.show(e.message, [], "bad"),
  };
}

/** The problem page: statement, editor, test cases and results for one problem. */
export async function startProblem(banner) {
  const { setSaveState, reportError } = helpers(banner);
  const problem = await api.get("/api/state");
  renderHeader(problem);
  const cloud = new CloudSync({ banner });
  renderStatement($("#statement"), problem.statement);
  setupSplitters($("#workspace"), $("#right"));
  setupTabs($("#left-tabs"), { statement: $("#statement"), reference: $("#reference") });
  const showTab = setupTabs($("#console-tabs"), { cases: $("#tab-cases"), result: $("#tab-result") });
  $("#tab-result").replaceChildren(emptyResult());
  $("#shortcut-hint").replaceChildren(...keyHints());

  const timer = new TimerWidget({
    root: $("#timer"), clock: $("#timer-clock"), main: $("#timer-btn"), toggle: $("#timer-toggle"),
    toggleIcon: $("#timer-toggle-icon"), stop: $("#timer-stop"), discard: $("#timer-discard"), keep: $("#timer-keep"),
    solved: $("#solved"),
    onAction: (action) => api.post("/api/timer", { action }).then((s) => { timer.set(s); cloud.kick(500); }).catch(reportError),
  });
  timer.set(problem.timer);

  const cases = new TestcasePanel($("#tab-cases"), { onError: reportError, onNotice: (m) => banner.show(m, [], "good") });
  setInputSpec(problem.io);
  cases.load(problem);

  const editor = new CodeEditor($("#editor"));
  await editor.init();
  const reference = new ReferencePanel($("#reference"), $("#reference-tab"), { getMonaco: () => editor.monaco, onError: reportError });
  reference.refresh();
  const updateShorthands = setupShorthands({ button: $("#lang-info"), pop: $("#lang-info-pop"), langs: problem.langs });
  const saver = new Saver(editor, { onState: setSaveState, onConflict: (doc) => sync.conflict(doc), onError: reportError, onSaved: (doc) => { updateShorthands(doc); cloud.kick(); } });
  const sync = new FileSync({ editor, saver, banner, setSaveState });
  const open = (doc) => {
    editor.open(doc);
    saver.synced();
    updateShorthands(editor.doc);
    $("#file-name").textContent = doc.file;
  };
  const doc = problem.solution || (await api.post("/api/solution/open", { lang: "python" }));
  open(doc);
  const setLang = setupLanguagePicker($("#lang"), problem.langs, doc.lang, async (lang) => {
    if (!(await saver.save())) return setLang(editor.doc.lang);
    try {
      open(await api.post("/api/solution/open", { lang }));
    } catch (e) {
      reportError(e);
      setLang(editor.doc.lang);
    }
  });

  setupCodeReset({
    root: $("#code-reset"), button: $("#reset-btn"), yes: $("#reset-yes"), no: $("#reset-no"),
    onReset: async () => {
      try {
        const r = await api.get("/api/starter", { lang: editor.doc.lang });
        editor.replace(r.code);
        saver.changed();
        editor.focus();
        banner.show("Reset to the starter code. Undo (Ctrl/Cmd + Z) brings your code back.", [], "good");
      } catch (e) {
        reportError(e);
      }
    },
  });

  const actions = new Actions({
    editor, saver, cases, showTab,
    runView: new RunResults($("#tab-result")),
    judgeView: new JudgeResults($("#tab-result")),
    buttons: { run: $("#btn-run"), test: $("#btn-test"), submit: $("#btn-submit") },
    onJudged: () => {
      api.get("/api/poll").then((r) => timer.set(r.timer)).catch(() => {});
      reference.refresh();
      cloud.now();
    },
  });
  for (const name of ["run", "test", "submit"]) $(`#btn-${name}`).title = shortcutTitle(name);
  $("#btn-run").addEventListener("click", () => actions.run());
  $("#btn-test").addEventListener("click", () => actions.test());
  $("#btn-submit").addEventListener("click", () => actions.submit());
  bindShortcuts(editor, actions);

  new Watcher({
    editor, saver,
    onTimer: (s) => timer.set(s),
    onExternalChange: (d) => sync.externalChange(d),
    onError: (e) => sync.connectionError(e),
    onRecover: () => banner.hide(),
  }).start();
  cloud.handle(problem.sync);
  editor.focus();
}
