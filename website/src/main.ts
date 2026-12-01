import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";
import { downloadJson } from "./export";

interface Split {
  split: number;
  truth: number[];
  ssme: number[];
  bbse: number[];
  labeled: number[];
  mae_ssme: number;
  mae_bbse: number;
  mae_labeled: number;
  prior_learned: number;
  prior_bbse: number;
  prior_labeled: number;
  prior_pooled_true: number;
}
interface Data extends StudyData {
  classifiers: string[];
  splits: Split[];
}

const PREFS_KEY = "study-043-bench";
const SAVED_SPLIT = 100;
const EXPORT_CLAIMS = ["C1", "C2", "C8", "C9"];
const NS = "http://www.w3.org/2000/svg";

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const $ = <T extends HTMLElement>(sel: string) => document.querySelector<T>(sel)!;

const pts = (x: number) => (x * 100).toFixed(2);
const acc = (x: number) => x.toFixed(3);

function el<K extends keyof HTMLElementTagNameMap>(tag: K, text?: string, cls?: string): HTMLElementTagNameMap[K] {
  const e = document.createElement(tag);
  if (text !== undefined) e.textContent = text;
  if (cls) e.className = cls;
  return e;
}
function svg(tag: string, attrs: Record<string, string | number>, text?: string): SVGElement {
  const e = document.createElementNS(NS, tag);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, String(v));
  if (text !== undefined) e.textContent = text;
  return e;
}

let data: Data;
let current: Split;
let other: Split | null = null;
let playback: Playback | null = null;
let wired = false;

function fillClaims(): void {
  const byId = new Map(data.claims.map((c) => [c.id, c]));
  document.querySelectorAll<HTMLElement>("[data-claim]").forEach((p) => {
    const c = byId.get(p.dataset.claim!);
    p.textContent = c ? c.text : "";
  });
  const list = $("#evidence-list");
  list.replaceChildren();
  for (const c of data.claims as (StudyData["claims"][number] & { evidence?: string[] })[]) {
    list.append(el("li", `${c.id}: ${(c.evidence ?? []).join(", ")}`));
  }
}

function errorsOf(s: Split, method: "ssme" | "bbse" | "labeled"): number[] {
  return s[method].map((v, i) => Math.abs(v - s.truth[i]));
}

function ledger(target: HTMLElement, s: Split): void {
  target.replaceChildren();
  const best = Math.min(s.mae_ssme, s.mae_bbse, s.mae_labeled);
  const rows: [string, string, boolean][] = [
    ["SSME accuracy MAE", `${pts(s.mae_ssme / 100)} points`, s.mae_ssme === best],
    ["BBSE accuracy MAE", `${pts(s.mae_bbse / 100)} points`, s.mae_bbse === best],
    ["Labeled alone MAE", `${pts(s.mae_labeled / 100)} points`, s.mae_labeled === best],
    ["Positive rate, SSME learned", acc(s.prior_learned), false],
    ["Positive rate, BBSE", acc(s.prior_bbse), false],
    ["Positive rate, labeled set", acc(s.prior_labeled), false],
    ["Positive rate, pooled truth", acc(s.prior_pooled_true), false],
  ];
  for (const [k, v, b] of rows) {
    target.append(el("dt", k), el("dd", v, b ? "best" : undefined));
  }
}

function drawChart(s: Split): void {
  const chart = $("#chart") as unknown as SVGSVGElement;
  [...chart.querySelectorAll(":scope > :not(desc)")].forEach((n) => n.remove());
  const all = [...s.truth, ...s.ssme, ...s.bbse, ...s.labeled];
  const lo = Math.floor(Math.min(...all) * 20) / 20;
  const hi = Math.ceil(Math.max(...all) * 20) / 20;
  const left = 150, right = 700, top = 36, rowH = 38;
  const x = (v: number) => left + ((v - lo) / (hi - lo)) * (right - left);
  const height = top + rowH * data.classifiers.length + 8;
  chart.setAttribute("viewBox", `0 0 720 ${height}`);
  for (let t = lo; t <= hi + 1e-9; t += 0.05) {
    chart.append(svg("line", { x1: x(t), x2: x(t), y1: top - 8, y2: height - 8, class: "axis" }));
    chart.append(svg("text", { x: x(t), y: 18, "text-anchor": "middle" }, t.toFixed(2)));
  }
  data.classifiers.forEach((name, i) => {
    const y = top + i * rowH + rowH / 2;
    const g = svg("g", { class: "row", "data-row": i });
    g.append(svg("rect", { x: 0, y: y - rowH / 2, width: 720, height: rowH, class: "row-band" }));
    g.append(svg("text", { x: 8, y: y + 4, class: "name" }, name));
    const tx = x(s.truth[i]);
    g.append(svg("line", { x1: tx, x2: x(s.labeled[i]), y1: y + 8, y2: y + 8, class: "t-lab" }));
    g.append(svg("line", { x1: tx, x2: x(s.bbse[i]), y1: y + 4, y2: y + 4, class: "t-bbse" }));
    g.append(svg("line", { x1: tx, x2: x(s.ssme[i]), y1: y, y2: y, class: "t-ssme" }));
    g.append(svg("circle", { cx: x(s.labeled[i]), cy: y + 8, r: 5, class: "m-lab" }));
    g.append(svg("rect", { x: x(s.bbse[i]) - 5, y: y - 1, width: 10, height: 10, class: "m-bbse" }));
    g.append(svg("circle", { cx: x(s.ssme[i]), cy: y, r: 5, class: "m-ssme" }));
    g.append(svg("line", { x1: tx, x2: tx, y1: y - 12, y2: y + 14, class: "m-truth" }));
    chart.append(g);
  });
  $("#chart-note").textContent = `Split ${s.split}. Axis: accuracy on the shifted target. Thread length is the estimate's error.`;
}

function rowCaption(s: Split, i: number): string {
  const e = (m: "ssme" | "bbse" | "labeled") => pts(errorsOf(s, m)[i]);
  return `${data.classifiers[i]}: true ${acc(s.truth[i])}; SSME off by ${e("ssme")} points, BBSE by ${e("bbse")}, labeled alone by ${e("labeled")}.`;
}

function highlight(i: number | "all" | null): void {
  document.querySelectorAll("#chart .row").forEach((r, j) => r.classList.toggle("on", i === "all" || i === j));
  $("#walk-caption").textContent = i === "all" || i === null ? "" : rowCaption(current, i);
}

function drawTable(s: Split): void {
  const body = document.querySelector("#classifier-table tbody")!;
  body.replaceChildren();
  data.classifiers.forEach((name, i) => {
    const tr = el("tr");
    const th = el("th", name);
    th.scope = "row";
    tr.append(th, el("td", acc(s.truth[i])), el("td", acc(s.ssme[i]), "ssme"), el("td", acc(s.bbse[i])), el("td", acc(s.labeled[i])));
    body.append(tr);
  });
}

function drawResult(): void {
  const box = $("#result");
  box.replaceChildren();
  if (!other) {
    box.append(el("h3", `Split ${current.split}, shifted target`));
    const dl = el("dl", undefined, "pair-list ledger");
    ledger(dl, current);
    box.append(dl);
    return;
  }
  box.append(el("h3", `Split ${current.split} against split ${other.split}, shifted target`));
  const wrap = el("div", undefined, "scroll-region");
  wrap.setAttribute("role", "region");
  wrap.setAttribute("aria-label", "Comparison table, scrolls sideways");
  wrap.tabIndex = 0;
  const t = el("table");
  t.append(el("caption", "Accuracy MAE in points and positive rates for the two splits"));
  const head = el("tr");
  for (const h of ["Measure", `Split ${current.split}`, `Split ${other.split}`]) {
    const th = el("th", h);
    th.scope = "col";
    head.append(th);
  }
  const thead = el("thead");
  thead.append(head);
  t.append(thead);
  const tb = el("tbody");
  const rows: [string, (s: Split) => string][] = [
    ["SSME MAE", (s) => pts(s.mae_ssme / 100)],
    ["BBSE MAE", (s) => pts(s.mae_bbse / 100)],
    ["Labeled alone MAE", (s) => pts(s.mae_labeled / 100)],
    ["Lower MAE", (s) => (s.mae_ssme < s.mae_bbse ? "SSME" : "BBSE")],
    ["SSME learned rate", (s) => acc(s.prior_learned)],
    ["Pooled true rate", (s) => acc(s.prior_pooled_true)],
  ];
  for (const [label, f] of rows) {
    const tr = el("tr");
    const th = el("th", label);
    th.scope = "row";
    tr.append(th, el("td", f(current)), el("td", f(other)));
    tb.append(tr);
  }
  t.append(tb);
  wrap.append(t);
  box.append(wrap);
}

function select(splitId: number, compareId: number | null): void {
  current = data.splits.find((s) => s.split === splitId) ?? data.splits[0];
  other = compareId === null ? null : data.splits.find((s) => s.split === compareId && s.split !== current.split) ?? null;
  ($("#split") as HTMLSelectElement).value = String(current.split);
  ($("#compare") as HTMLSelectElement).value = other ? String(other.split) : "";
  playback?.reset();
  drawChart(current);
  drawTable(current);
  drawResult();
  if (reducedMotion.matches) showAllRows();
  else { highlight(null); $("#playstate").textContent = "ready"; }
  writePrefs(PREFS_KEY, { split: current.split, compare: other?.split ?? null });
}

function showAllRows(): void {
  highlight("all");
  const list = $("#walk-all");
  list.replaceChildren(...data.classifiers.map((_, i) => el("li", rowCaption(current, i))));
  list.hidden = false;
}

function render(d: StudyData): void {
  data = d as Data;
  if (!Array.isArray(data.splits) || !Array.isArray(data.classifiers) || data.splits.length === 0) throw new Error("unexpected data shape");
  fillClaims();
  const saved = data.splits.find((s) => s.split === SAVED_SPLIT) ?? data.splits[0];
  $("#saved-caption").textContent = `Split ${saved.split}, shifted target. Lowest error is marked.`;
  ledger($("#saved-ledger"), saved);

  const splitSel = $("#split") as HTMLSelectElement;
  const cmpSel = $("#compare") as HTMLSelectElement;
  splitSel.replaceChildren(...data.splits.map((s) => new Option(`Split ${s.split}`, String(s.split))));
  cmpSel.replaceChildren(new Option("No second split", ""), ...data.splits.map((s) => new Option(`Split ${s.split}`, String(s.split))));

  const prefs = readPrefs<{ split: unknown; compare: unknown }>(PREFS_KEY, { split: saved.split, compare: null });
  const startSplit = typeof prefs.split === "number" ? prefs.split : saved.split;
  const startCompare = typeof prefs.compare === "number" ? prefs.compare : null;

  if (!wired) {
    wired = true;
    splitSel.addEventListener("change", () => select(Number(splitSel.value), other?.split ?? null));
    cmpSel.addEventListener("change", () => select(current.split, cmpSel.value === "" ? null : Number(cmpSel.value)));
    $("#open-saved").addEventListener("click", () => {
      select(saved.split, null);
      $("#bench").scrollIntoView({ behavior: reducedMotion.matches ? "auto" : "smooth" });
      splitSel.focus({ preventScroll: true });
    });
    $("#export").addEventListener("click", () => {
      const pack = (s: Split) => ({ split: s.split, classifiers: data.classifiers, truth: s.truth, ssme: s.ssme, bbse: s.bbse, labeled: s.labeled, mae_ssme: s.mae_ssme, mae_bbse: s.mae_bbse, mae_labeled: s.mae_labeled });
      const splits = other ? [pack(current), pack(other)] : [pack(current)];
      downloadJson(`ssme-shift-split-${current.split}${other ? "-vs-" + other.split : ""}.json`, { source: data.source, setting: "unlabeled pool at positive rate 0.30, shifted target", splits }, data, EXPORT_CLAIMS);
    });
    const playState = $("#playstate");
    playback = new Playback(data.classifiers.length, 1200, (i) => highlight(i), (s) => { playState.textContent = s; });
    $("#play").addEventListener("click", () => { if (playState.textContent !== "paused") playback!.jump(0); playback!.play(); });
    $("#pause").addEventListener("click", () => playback!.pause());
    $("#reset").addEventListener("click", () => { playback!.reset(); highlight(null); playState.textContent = "ready"; });
    if (reducedMotion.matches) {
      for (const id of ["#play", "#pause", "#reset", "#playstate"]) $(id).hidden = true;
    }
  }
  select(startSplit, startCompare);
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  status.hidden = false;
  errorBox.hidden = true;
  try {
    const d = await loadData();
    render(d);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
    status.hidden = true;
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

$("#retry").addEventListener("click", () => void start());
void start();
