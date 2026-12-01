/** The Reset button in the Code header, with an inline confirmation instead of a dialog. */
export function setupCodeReset({ root, button, yes, no, onReset }) {
  const set = (state) => {
    root.dataset.state = state;
    if (state === "confirm") yes.focus();
  };
  button.addEventListener("click", () => set("confirm"));
  no.addEventListener("click", () => set("idle"));
  root.addEventListener("keydown", (e) => {
    if (e.key === "Escape") set("idle");
  });
  yes.addEventListener("click", async () => {
    set("idle");
    await onReset();
  });
  set("idle");
}
