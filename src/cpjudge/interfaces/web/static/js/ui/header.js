/** Title, difficulty and limits. */
export function renderHeader(problem) {
  document.title = `${problem.title} · judge`;
  document.getElementById("title").textContent = problem.title;
  const diff = document.getElementById("difficulty");
  diff.textContent = problem.difficulty;
  diff.dataset.level = problem.difficulty;
  document.getElementById("limits").textContent = `Time limit ${problem.time_limit.toFixed(1)} s`;
}

export function setupLanguagePicker(select, langs, current, onPick) {
  select.replaceChildren(...langs.map(({ name }) => new Option(name, name)));
  select.value = current;
  select.addEventListener("change", () => onPick(select.value));
  return (lang) => {
    select.value = lang;
  };
}
