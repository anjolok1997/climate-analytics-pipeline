import {html} from "npm:htl";

let count = 0;

// Makes a chart readable without seeing it: the chart becomes one image with a text description.
// Charts whose bars are links keep their links reachable, so they are a labelled group instead.
export function describe(chart, text, {label, links = false} = {}) {
  const svg = chart.matches("svg") ? chart : chart.querySelector(":scope > svg");
  const id = `chart-description-${++count}`;
  const description = html`<p class="sr-only" id=${id}>${text}</p>`;
  svg.setAttribute("role", links ? "group" : "img");
  svg.setAttribute("aria-label", label ?? chart.querySelector?.("h2")?.textContent ?? "Chart");
  svg.setAttribute("aria-describedby", id);
  if (chart === svg) return html`<div>${chart}${description}</div>`;
  chart.append(description);
  return chart;
}

const trim = (x) => String(x).replace(/\s+/g, " ").trim();

// "Values run from … in … to … in …": for any chart that shows one value over time.
export function trendText(rows, x, y, say) {
  const ok = rows.filter((d) => d[y] != null);
  const first = ok[0], last = ok.at(-1);
  const high = ok.reduce((a, d) => (d[y] > a[y] ? d : a)), low = ok.reduce((a, d) => (d[y] < a[y] ? d : a));
  return `${trim(say(first[y]))} in ${trim(first[x])}, ${trim(say(last[y]))} in ${trim(last[x])}. The highest is ${trim(say(high[y]))} in ${trim(high[x])} and the lowest is ${trim(say(low[y]))} in ${trim(low[x])}.`;
}

// "Largest: A (1), B (2), C (3). Smallest shown: Z (0)": for a ranked set of bars.
export function rankText(rows, name, value, say, n = 3) {
  const sorted = [...rows].sort((a, b) => b[value] - a[value]);
  const list = (items) => items.map((d) => `${trim(d[name])} (${trim(say(d[value]))})`).join(", ");
  return `${rows.length} bars. Largest: ${list(sorted.slice(0, n))}. Smallest shown: ${list(sorted.slice(-1))}.`;
}
