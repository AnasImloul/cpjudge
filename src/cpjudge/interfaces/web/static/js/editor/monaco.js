const CDN = "https://cdn.jsdelivr.net/npm/monaco-editor@0.52.2/min";
const MONACO_LANG = {
  python: "python", cpp: "cpp", c: "c", go: "go", rust: "rust",
  java: "java", js: "javascript", ts: "typescript", ruby: "ruby",
};
const darkQuery = window.matchMedia("(prefers-color-scheme: dark)");

function loadMonaco() {
  // Workers can't load cross-origin scripts directly; bootstrap them from a data: URL.
  const boot = `self.MonacoEnvironment={baseUrl:'${CDN}/'};importScripts('${CDN}/vs/base/worker/workerMain.js');`;
  window.MonacoEnvironment = { getWorkerUrl: () => `data:text/javascript;charset=utf-8,${encodeURIComponent(boot)}` };
  window.require.config({ paths: { vs: `${CDN}/vs` } });
  return new Promise((resolve, reject) => window.require(["vs/editor/editor.main"], () => resolve(window.monaco), reject));
}

/** A Monaco theme built from the page's CSS tokens, so the editor sits flush in its panel. */
function applyTheme(monaco) {
  const css = getComputedStyle(document.documentElement);
  const v = (name) => css.getPropertyValue(name).trim();
  monaco.editor.defineTheme("judge", {
    base: darkQuery.matches ? "vs-dark" : "vs",
    inherit: true,
    rules: [],
    colors: {
      "editor.background": v("--panel"),
      "editorGutter.background": v("--panel"),
      "editor.lineHighlightBackground": v("--line-hl"),
      "editor.lineHighlightBorder": "#00000000",
      "editorLineNumber.foreground": `${v("--faint")}99`,
      "editorLineNumber.activeForeground": v("--dim"),
      "editorIndentGuide.background1": v("--border"),
      "editorIndentGuide.activeBackground1": v("--border-strong"),
      "editorWidget.background": v("--panel-head"),
      "editorWidget.border": v("--border"),
      "editorOverviewRuler.border": "#00000000",
      "scrollbarSlider.background": `${v("--scroll")}80`,
      "scrollbarSlider.hoverBackground": `${v("--scroll")}c0`,
      "scrollbarSlider.activeBackground": v("--scroll"),
    },
  });
  monaco.editor.setTheme("judge");
}

function baseOptions() {
  return {
    theme: "judge",
    lineHeight: 21,
    renderLineHighlightOnlyWhenFocus: true,
    smoothScrolling: true,
    scrollbar: { verticalScrollbarSize: 10, horizontalScrollbarSize: 10 },
    automaticLayout: true,
    fontSize: 14,
    fontFamily: getComputedStyle(document.documentElement).getPropertyValue("--mono").trim(),
    minimap: { enabled: false },
    scrollBeyondLastLine: false,
    padding: { top: 12, bottom: 12 },
  };
}

/** A read-only view of some code, styled like the editor. */
export function createViewer(monaco, node, { code, lang }) {
  return monaco.editor.create(node, {
    ...baseOptions(), value: code, language: MONACO_LANG[lang] || "plaintext", readOnly: true, domReadOnly: true,
  });
}

/** The code editor. `doc` is the open file: {file, lang, mtime}. */
export class CodeEditor {
  constructor(node) {
    this.node = node;
    this.doc = null;
    this.listeners = [];
    this.silent = false;
  }

  async init() {
    this.monaco = await loadMonaco();
    this.node.replaceChildren();
    applyTheme(this.monaco);
    this.editor = this.monaco.editor.create(this.node, { ...baseOptions(), value: "", language: "plaintext", tabSize: 4 });
    darkQuery.addEventListener("change", () => applyTheme(this.monaco));
    this.editor.onDidChangeModelContent(() => {
      if (!this.silent) this.listeners.forEach((fn) => fn());
    });
  }

  onChange(fn) {
    this.listeners.push(fn);
  }

  open(doc) {
    this.doc = { file: doc.file, lang: doc.lang, mtime: doc.mtime, function: doc.function };
    const model = this.editor.getModel();
    this.monaco.editor.setModelLanguage(model, MONACO_LANG[doc.lang] || "plaintext");
    model.updateOptions({ insertSpaces: doc.lang !== "go", tabSize: 4 });
    this.silent = true;
    model.setValue(doc.code);
    this.silent = false;
  }

  /** Replace the text but keep undo history (used when the file changes on disk). */
  replace(code) {
    const model = this.editor.getModel();
    this.silent = true;
    model.pushEditOperations([], [{ range: model.getFullModelRange(), text: code }], () => null);
    this.silent = false;
  }

  value() {
    return this.editor.getValue();
  }

  /** Bind a shortcut inside the editor. keys: e.g. ["CtrlCmd", "Enter"]. */
  bind(keys, fn) {
    const { KeyMod, KeyCode } = this.monaco;
    const code = keys.reduce((acc, k) => acc | (KeyMod[k] ?? KeyCode[k]), 0);
    this.editor.addCommand(code, fn);
  }

  focus() {
    this.editor.focus();
  }
}
