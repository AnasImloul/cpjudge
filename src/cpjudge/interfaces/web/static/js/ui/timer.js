import { fmtClock } from "../core/verdicts.js";

/** The solve timer pill. Server state arrives through set(); the clock ticks locally.
 *  Discarding asks for confirmation inline instead of a browser dialog. */
export class TimerWidget {
  constructor({ root, clock, main, toggle, toggleIcon, stop, discard, keep, solved, onAction }) {
    Object.assign(this, { root, clock, main, toggle, toggleIcon, stop, solved, onAction });
    this.state = { running: false };
    this.confirming = false;
    this.syncedAt = performance.now();
    main.addEventListener("click", () => this.state.running || this.onAction("start"));
    toggle.addEventListener("click", () => this.onAction(this.state.paused ? "resume" : "pause"));
    stop.addEventListener("click", () => this.confirm(true));
    keep.addEventListener("click", () => this.confirm(false));
    discard.addEventListener("click", () => {
      this.confirming = false;
      this.onAction("stop");
    });
    setInterval(() => this.renderClock(), 500);
  }

  set(state) {
    this.state = state;
    this.syncedAt = performance.now();
    if (!state.running) this.confirming = false;
    this.render();
  }

  confirm(on) {
    this.confirming = on;
    this.render();
  }

  seconds() {
    const { running, paused, active = 0 } = this.state;
    if (!running) return 0;
    return paused ? active : active + (performance.now() - this.syncedAt) / 1000;
  }

  render() {
    const { running, paused, solved } = this.state;
    this.root.dataset.state = this.confirming ? "confirm" : !running ? "idle" : paused ? "paused" : "running";
    this.main.title = running ? (paused ? "Timer paused" : "Solve timer") : "Start the solve timer";
    this.toggleIcon.setAttribute("href", `icons.svg#${paused ? "play" : "pause"}`);
    this.toggle.setAttribute("aria-label", paused ? "Resume timer" : "Pause timer");
    this.toggle.title = paused ? "Resume" : "Pause";
    this.solved.hidden = !solved;
    this.renderClock();
  }

  renderClock() {
    this.clock.textContent = fmtClock(this.seconds());
  }
}
