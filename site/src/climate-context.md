---
title: Climate context
---

```js
import {note, COLORS} from "./components/common.js";
import {describe, trendText} from "./components/describe.js";
const meta = FileAttachment("data/meta.json").json();
const warming = FileAttachment("data/warming.json").json();
const findings = FileAttachment("data/findings.json").json();
```

# Climate context

<p class="q">What warming are we already in, and what is at stake? Context for the emissions pages, not cause: nothing here links an event to one country's emissions.</p>

## How much warmer is the world?

<div class="pipeline">

```js
const temp = warming.temperature;
const last = temp.at(-1);
const F8 = findings.rows.find((d) => d.finding_id === "F8");
const nasaRank = ["", "", "2nd", "3rd"][F8.value_3] ?? `${F8.value_3}th`;
```

<div class="answer">
<p><b>How much warmer.</b> ${last.year} was <b>${last.anomaly_vs_1880_1900_c.toFixed(2)} °C</b> above the 1880–1900 average in NASA's record.</p>
<p><b>Since when.</b> The ${F8.n_countries} warmest years since 1880 are all 2015 or later.</p>
<p><b>How sure.</b> NASA ranks ${last.year} as the ${nasaRank} warmest year${last.year === 2025 ? " and Copernicus (ERA5, below) ranks it 3rd. The datasets differ by about 0.1 °C, and each ranking is right for its own data" : ""}.</p>
</div>

```js
describe(Plot.plot({title: "Global mean surface temperature, 1880 to " + last.year, height: 300, x: {tickFormat: "d", label: null},
  y: {label: "°C above the 1880–1900 average", grid: true},
  marks: [Plot.ruleY([0]), Plot.dot(temp, {x: "year", y: "anomaly_vs_1880_1900_c", r: 2, fill: COLORS.temperature, fillOpacity: 0.85, channels: {Year: (d) => String(d.year)}, tip: {format: {x: false}}}),
          Plot.lineY(temp, {x: "year", y: "anomaly_10yr_mean_vs_1880_1900_c", stroke: COLORS.temperature, strokeWidth: 2})]}),
  `°C above the 1880–1900 average, one dot for each year and a line for the 10-year mean. Yearly values: ${trendText(temp, "year", "anomaly_vs_1880_1900_c", (v) => `${v.toFixed(2)} °C`)} The 10-year mean was ${last.anomaly_10yr_mean_vs_1880_1900_c.toFixed(2)} °C in ${last.year}.`)
```

${note({unit: "°C, annual mean (dots) and 10-year mean (line)", source: "NASA's Goddard Institute for Space Studies (GISTEMP v4)", year: last.year,
  basis: `Shifted by us to an 1880–1900 baseline: NASA publishes anomalies against 1951–1980; we add ${last.rebase_shift_c.toFixed(2)} °C, recomputed on every build. The IPCC uses 1850–1900, which GISTEMP doesn't reach; datasets differ by about 0.1 °C.`})}
</div>

<div class="handchecked">

**Checked by hand on 30 Nov 2026; many figures re-checked on 12 Dec; IPCC, Vogel & Hickel and carbon-budget figures re-checked on 18 Dec. The IPCC coral-reef figure was not re-checked.** Every number shows its source and "as of" date; these are not refreshed automatically.

**Three numbers for the same warming**

| Number | What it is | Source, as of |
|---|---|---|
| **1.37 °C** | human-caused warming in 2025, a long-term estimate, with natural swings removed | Forster et al. 2026, published Jun 2026 [1] |
| **1.41 °C** | 2025 as one observed year, shifted by us to NASA's 1880–1900 baseline (the chart above) | NASA GISTEMP |
| **1.47 °C** | 2025 as one observed year, the third warmest | Copernicus (ERA5), Jan 2026 [2] |

They differ because they answer different questions (a long-term estimate or one single year) and use different datasets and starting years. About 0.1 °C between datasets is normal.

**Temperature baseline:** unless stated otherwise, every warming figure in the hand-checked facts below is **above 1850–1900**, the IPCC's "pre-industrial" reference. The NASA chart above uses 1880–1900.

<details class="more"><summary>How warm are we now?</summary>

**Between 1.4 and 1.5 °C above pre-industrial, depending on the measure; 2024 is the warmest year on record.**

| Number | What kind | Source, as of |
|---|---|---|
| **1.60 °C** in 2024, the warmest year on record | one observed year (ERA5 dataset) | Copernicus, Jan 2026 [2] |
| 2026: **more than 70% chance** of being as warm as or warmer than 2024, and "virtually certain" to exceed 1.5 °C | forecast, using data to November | Copernicus, Dec 2026 [3] |

- 2023–2025 was the first three-year period above 1.5 °C. [2]
- November 2026 was the first month on record above 2 °C, at **2.05 °C** (ERA5), and the warmest November on record. One month above 2 °C does not mean the Paris limit has been crossed. [3]
- **Note:** a single year above 1.5 °C is not the same as crossing the Paris 1.5 °C limit, which refers to a 20-year average.
- Temperature datasets differ slightly. NASA GISTEMP, shifted by us to its 1880–1900 average (the chart above), gives 2024 at 1.50 °C; Copernicus, against 1850–1900, gives 1.60 °C. About 0.1 °C apart.

</details>

<details class="more"><summary>What do current policies lead to?</summary>

**About 2.8 °C of warming this century if current policies continue, and about 2.6 °C if every national pledge is met.**

- **Warming by 2100**, according to the UN Environment Programme's Emissions Gap Report 2026 (21 Oct 2026) [6]:

| If… | Warming this century |
|---|---|
| current policies continue | could reach **2.8 °C**, and keep rising after that |
| all national pledges (NDCs) are met | **2.6 °C** |
| pledges and the additional net-zero targets are all met | **2.1 °C** ("the most optimistic scenario") |

- **Projected fossil CO₂ in 2026 (excluding land use): 38.2 Gt CO₂, down 0.4% on 2025.** Global Carbon Budget 2026, Nov 2026. [5]
  - This is a projection for a year that hasn't finished yet.
  - The country charts on the other pages use OWID's data, which ends at 2025, so totals can differ slightly.

</details>

<details class="more"><summary>What would 1.5 °C have needed?</summary>

**Cutting fast and early: about 48% less CO₂ by 2030 than in 2019 (IPCC), with about 150 billion tonnes of CO₂ left in the budget, under four years at today's rate.**

- **What 1.5 °C would have needed (IPCC, 2023):** 1.5 °C pathways with no or limited overshoot cut CO₂ by **48%** (range 36–69%) and all greenhouse gases by **43%** by 2030, compared with 2019. [7]
  - This uses a different base year from UNEP (2019, not 2025), so the two aren't directly comparable.
- **Remaining carbon budget for keeping warming to 1.5 °C: 150 Gt CO₂** from the start of 2027, for a 50% chance, less than four years at the current rate. GCB 2026 (preprint, not yet peer-reviewed), Nov 2026. [5]
  - Budget estimates change between editions and between research groups.
- The "lowest possible" path from here would still overshoot: warming peaks at **1.7–1.8 °C** around mid-century and returns to or below 1.5 °C by 2100 (about a 50% chance).
  - It needs greenhouse gas emissions **18% lower by 2030, 45% by 2035 and 69% by 2040**, compared with 2025. [6]
  - It also needs about **320 billion tonnes of CO₂** taken out of the air and stored permanently over this century, around eight years of 2024's global CO₂ emissions. UNEP says the chances of achieving this are uncertain. [6]
  - Full delivery of the national pledges would cut only 5–8% by 2030. [6]

</details>

<details class="more"><summary>What does more warming mean?</summary>

**Each extra bit of warming brings more extreme heat, higher seas and more loss of coral reefs.**

Ranges below are the IPCC's "likely" or "very likely" ranges, not hard limits.

- **Where 2.8 °C fits in:** current policies (about 2.8 °C) sit close to the IPCC's **intermediate scenario (SSP2-4.5)**. That scenario warms the world **2.1–3.5 °C** by 2081–2100 (very likely range). [8] The scenarios aren't an exact match for UNEP's estimate; this only places it.
- **Extreme heat** (IPCC AR6, 2021) [8]. How often does a heat extreme over land that happened once in 50 years before industrialisation happen now, and how much hotter is it than that same event was?

| Global warming level | How often | How much hotter |
|---|---|---|
| **1 °C**: the IPCC's reference for the present, roughly the 2010s (2011–2020 was 1.09 °C) | about 4.8 times as often | +1.2 °C |
| 1.5 °C | 8.6 times | +2.0 °C |
| 2 °C | 13.9 times | +2.7 °C |
| 4 °C | 39.2 times | +5.3 °C |

  - Human-caused warming is already **about 1.37 °C** (see "Three numbers for the same warming" above), so the frequency today lies between the 1 °C and 1.5 °C rows, above 4.8 times.
- **Sea level by 2100**, compared with 1995–2014 (IPCC AR6, 2021) [9]:
  - 0.28–0.55 m in the very low scenario (SSP1-1.9)
  - 0.44–0.76 m in the intermediate scenario (SSP2-4.5), roughly the current-policies path
  - 0.63–1.01 m in the very high scenario (SSP5-8.5)
  - The rise continues after 2100.
- **Coral reefs** decline by a further 70–90% at 1.5 °C, and by more than 99% at 2 °C (IPCC SR1.5, 2018). "Further" means beyond the losses already seen when the report came out. [10]
- **People:** about 3.3–3.6 billion people live in places highly vulnerable to climate change (IPCC, 2023). [11]

</details>

<details class="more"><summary>What did Europe see in summer 2026?</summary>

**Western Europe had its warmest summer on record.**

- **Records** (Copernicus, 2 Oct 2026) [12]:
  - Western Europe had its warmest summer on record, averaging 21.7 °C (an average temperature, not warming); Europe as a whole had its third warmest.
  - 52% of the continent had at least "very strong" heat stress by the end of the season.
  - "Strong" heat stress hit western Europe on a record 41 days.
- **The sea:** sea temperatures were at or near record along much of the Atlantic coast and the western and central Mediterranean, with strong to exceptional marine heatwaves. [12]
  - From January to June 2026, around 80% of the Mediterranean had strong, severe or extreme marine heatwave conditions (Copernicus Marine, 1 Jul 2026). [13]
- **The June heatwave, 18–29 June.** This is a **rapid attribution study** by World Weather Attribution (26 Jun 2026): not peer-reviewed when published, and partly based on forecasts. [14] It found:
  - in 1976, temperatures like these would have been "virtually impossible" in June;
  - days would have been about 3.5 °C cooler then, and about 2 °C cooler in 2003;
  - the hottest days in the region are warming at about three times the global rate.
- **Caveat:** these figures cover Europe only. Other regions had their own extremes, which aren't covered here.

</details>

<details class="more"><summary>Is there any good news?</summary>

**Yes: some countries have cut emissions for years, clean energy is much cheaper, and renewables passed coal in 2025. But not fast enough.**

- **Countries cutting emissions:** at least 18 countries have cut emissions for more than 10 years, both what they produce at home and what they consume (IPCC, 2022). [15]
  - The dashboard's own count, on the Decoupling page, uses a different period and method, so it may differ.
- **Cheaper clean energy:** solar costs fell **85%**, wind **55%** and lithium-ion batteries **85%** from 2010 to 2019 (IPCC, 2022). [16]
- **Renewables passed coal:** in 2025 renewables (including hydro and bioenergy) produced **33.8%** of the world's electricity and coal **33.0%**. Wind and solar met **99%** of the growth in electricity demand (Ember, Apr 2026). [17]
  - Ember's "renewables" include hydro and bioenergy; the Power page's low-carbon share adds nuclear.
- **But not fast enough:** one study found that 11 high-income countries cut their consumption-based CO₂ emissions while growing in 2013–2019. At those rates, a 95% cut would take **more than 220 years** on average. [18]
  - The study measures progress against a "fair share" of the remaining carbon budget, which is one framing among several.
- **Bottom line:** the danger is real, and part of it is already here. How bad it gets depends on how fast emissions fall. Every tenth of a degree avoided matters.

</details>

<details class="more"><summary>What is El Niño doing this year?</summary>

**A strong El Niño is under way and likely to last into early 2027. It adds short-term heat on top of the long-term trend.** The next section looks at what El Niño does.

- NOAA has an **El Niño Advisory** in place. The Niño-3.4 index was **+2.3 °C** above average in November (the recent average, not pre-industrial), slightly lower than the month before. A strong to very strong El Niño is likely through January–March 2027 (more than 81% chance), before weakening in the Northern Hemisphere spring. As of NOAA's update of 10 Dec 2026; next update 14 Jan 2027. [4]
- El Niño adds short-term heat on top of the long-term trend; it doesn't cause the trend.

</details>

<details class="more"><summary>Caveats (hand-checked facts)</summary>

- These are hand-checked facts, not pipeline data. They go out of date within months and are re-checked by hand. Each carries its "as of" date.
- All temperatures are above 1850–1900 unless stated otherwise. Datasets differ by about 0.1 °C.
- IPCC ranges are "likely" or "very likely" ranges, not hard limits.
- Projections (2026 CO₂, warming by 2100) are model estimates, not observations.
- Carbon-budget figures change between editions and between research groups.
- Rapid attribution studies are preliminary.
- "What did Europe see in summer 2026?" covers Europe only.
- Older IPCC figures (2018–2023) predate the latest data.

</details>

</div>

## What does El Niño do to the climate?

<p class="q">El Niño is a warm patch in the tropical Pacific that returns every few years. It nudges the world's temperature for a year or two. It says nothing about any country's CO₂.</p>

### El Niño shows us the future early

<div class="pipeline">

```js
const winterR = new Map(warming.roni.filter((d) => d.season === "DJF").map((d) => [d.year, d.roni_c]));
const steps = [];
{
  let best = -Infinity;
  for (const d of temp) {
    if (d.anomaly_vs_1880_1900_c > best) {
      best = d.anomaly_vs_1880_1900_c;
      if (d.year >= 1980 && (winterR.get(d.year) ?? 0) >= 1.0) {
        const c = temp.find((e) => e.year > d.year && e.anomaly_10yr_mean_vs_1880_1900_c >= best);
        steps.push({year: d.year, temp: best, winter: winterR.get(d.year), caught: c?.year ?? null, end: c?.year ?? last.year});
      }
    }
  }
}
const caughtN = steps.filter((s) => s.caught).length;
const sg2 = (v) => (v >= 0 ? "+" : "−") + Math.abs(v).toFixed(2);
const yearList = (a) => a.length < 2 ? a.join("") : a.slice(0, -1).join(", ") + " and " + a.at(-1);
```

<div class="answer">In ${yearList(steps.map((s) => s.year))}, the world set a new heat record in a year that began with an El Niño winter. El Niño fades within a year or two, but the warming underneath does not: the 10-year average has since reached ${caughtN} of those ${steps.length} records. How quickly today's records become normal depends on how fast emissions fall, which is what the rest of this site tracks.</div>

```js
resize((width) => describe(Plot.plot({width, title: "Each El Niño record, and when the 10-year average caught up", height: 340, x: {tickFormat: "d", label: null, domain: [1975, last.year + 1]},
  y: {label: "°C above the 1880–1900 average", grid: true},
  marks: [Plot.ruleY([0]),
          Plot.dot(temp.filter((d) => d.year >= 1975), {x: "year", y: "anomaly_vs_1880_1900_c", r: 2.5, fill: "#6b7280", fillOpacity: 0.85, channels: {Year: (d) => String(d.year)}, tip: {format: {x: false}}}),
          Plot.lineY(temp.filter((d) => d.year >= 1975), {x: "year", y: "anomaly_10yr_mean_vs_1880_1900_c", stroke: COLORS.temperature, strokeWidth: 2}),
          Plot.link(steps, {x1: "year", x2: "end", y1: "temp", y2: "temp", stroke: "#d95f02", strokeDasharray: "5,4", strokeWidth: 1.5}),
          Plot.dot(steps.filter((s) => s.caught), {x: "caught", y: "temp", r: 5, fill: "white", stroke: COLORS.temperature, strokeWidth: 2}),
          Plot.dot(steps, {x: "year", y: "temp", r: 6, fill: "#d95f02", stroke: "white", channels: {Year: (d) => String(d.year)}, tip: {format: {x: false}}}),
          Plot.text(steps, {x: "year", y: "temp", text: (d) => String(d.year), dy: -12, fontSize: 12, fill: "#111", stroke: "white", strokeWidth: 3, paintOrder: "stroke"})]}),
  `°C above the 1880–1900 average, one grey dot for each year from 1975 to ${last.year} and a line for the 10-year mean. Orange dots mark the ${steps.length} record years that began with an El Niño winter: ${steps.map((s) => `${s.year} (${s.temp.toFixed(2)} °C)`).join(", ")}. The 10-year mean has reached ${caughtN} of them.`))
```

<ul class="steps">${steps.map((s) => html`<li><b>${s.year}:</b> ${s.temp.toFixed(2)} °C, a new record (winter El Niño reading ${sg2(s.winter)} °C). ${s.caught ? `The 10-year average reached that level in ${s.caught}.` : `The 10-year average is ${last.anomaly_10yr_mean_vs_1880_1900_c.toFixed(2)} °C in ${last.year} and has not reached it yet.`}</li>`)}</ul>

${note({unit: "°C above the 1880–1900 average; orange dot = record year that began with an El Niño winter, dashed line = until the 10-year average (ring) reached it", source: "NASA's Goddard Institute for Space Studies (GISTEMP v4) for temperature, NOAA Climate Prediction Center (RONI) for El Niño", year: `1975 to ${last.year}`,
  basis: "Our own reading of both records, not a published method. An El Niño winter is a Dec–Feb reading of +1.0 °C or more. The 10-year average is the one stored in the pipeline, which averages each year with the nine before it. This describes the past and is not a forecast."})}
</div>

### How much does El Niño move one year?

<div class="pipeline">

```js
const roni = warming.roni.filter((d) => d.year >= 2000).map((d) => ({...d, t: d.year + (d.season_index - 0.5) / 12}));
const lastR = roni.at(-1);
```

```js
resize((width) => describe(Plot.plot({width, title: "Relative Oceanic Niño Index (RONI), 3-month seasons", height: 220, x: {label: null, tickFormat: "d"}, y: {label: "°C", grid: true},
  color: {domain: ["El Niño", "Neutral", "La Niña"], range: ["#d95f02", "#6b7280", "#1f77b4"], legend: true},
  marks: [Plot.ruleY([0]), Plot.ruleY([0.5, -0.5], {strokeDasharray: "3,3", stroke: "#6b7280"}),
          Plot.rectY(roni, {x1: (d) => d.t - 1 / 24, x2: (d) => d.t + 1 / 24, y: "roni_c", fill: "enso_phase", channels: {Season: (d) => `${d.season} ${d.year}`, Phase: "enso_phase"}, fillOpacity: (d) => (d.provisional ? 0.4 : 1), stroke: (d) => (d.provisional ? d.enso_phase : null), strokeWidth: 1.5, tip: {format: {x: false, fill: false}}})]}),
  `°C, one bar for each 3-month season from ${roni[0].season} ${roni[0].year} to ${lastR.season} ${lastR.year}. ${trendText(roni.map((d) => ({...d, when: `${d.season} ${d.year}`})), "when", "roni_c", (v) => `${v.toFixed(2)} °C`)} The latest season is in the ${lastR.enso_phase} phase.`))
```

${note({unit: "°C (relative index)", source: "NOAA Climate Prediction Center, Relative Oceanic Niño Index (RONI), public domain", year: `${lastR.season} ${lastR.year} (latest 2 seasons provisional, shown paler)`,
  basis: "RONI is NOAA's official ENSO index. It is a different measure from the monthly Niño-3.4 value under \"What is El Niño doing this year?\", so the two numbers are not comparable."})}

```js
const T = new Map(warming.temperature.map((d) => [d.year, d.anomaly_vs_1880_1900_c]));
const winters = warming.roni.filter((d) => d.season === "DJF" && !d.provisional && d.year >= 1981 && T.has(d.year));
const mean = (a) => a.reduce((s, v) => s + v, 0) / a.length;
const mx = mean(winters.map((d) => d.year)), my = mean(winters.map((d) => T.get(d.year)));
const slope = winters.reduce((s, d) => s + (d.year - mx) * (T.get(d.year) - my), 0) / winters.reduce((s, d) => s + (d.year - mx) ** 2, 0);
const icpt = my - slope * mx;
const pts = winters.map((d) => ({year: d.year, roni: d.roni_c, phase: d.enso_phase, temp: T.get(d.year), diff: T.get(d.year) - (icpt + slope * d.year)}));
const sx = Math.sqrt(mean(pts.map((d) => (d.roni - mean(pts.map((e) => e.roni))) ** 2))), sy = Math.sqrt(mean(pts.map((d) => (d.diff - mean(pts.map((e) => e.diff))) ** 2)));
const r2 = (mean(pts.map((d) => d.roni * d.diff)) - mean(pts.map((d) => d.roni)) * mean(pts.map((d) => d.diff))) ** 2 / (sx * sx * sy * sy);
const by = (ph) => pts.filter((d) => d.phase === ph);
const avg = (ph) => mean(by(ph).map((d) => d.diff));
const gap = avg("El Niño") - avg("La Niña");
const strong = pts.filter((d) => d.roni >= 1.5);
const sg = (v) => (v >= 0 ? "+" : "−") + Math.abs(v).toFixed(2);
```

```js
const pick = view(Inputs.select([null, ...pts.map((d) => d.year).reverse()], {label: "Highlight a year", format: (d) => d ?? "none"}));
```

```js
resize((width) => describe(Plot.plot({width, title: `Each dot is one year, ${pts[0].year} to ${pts.at(-1).year}`, height: 340, marginLeft: 50,
  x: {label: "El Niño reading, Dec–Feb winter (°C) →", grid: true},
  y: {label: "↑ °C vs warming trend", grid: true},
  color: {domain: ["El Niño", "Neutral", "La Niña"], range: ["#d95f02", "#6b7280", "#1f77b4"], legend: true},
  marks: [Plot.ruleY([0]), Plot.ruleX([-0.5, 0.5], {strokeDasharray: "3,3", stroke: "#6b7280"}),
          Plot.dot(pts, {x: "roni", y: "diff", fill: "phase", r: (d) => (d.year === pick ? 8 : 4.5), fillOpacity: (d) => (pick == null || d.year === pick ? 0.9 : 0.35),
            channels: {Year: (d) => String(d.year), Phase: "phase"}, tip: {format: {x: (v) => sg(v) + " °C", y: (v) => sg(v) + " °C", fill: false}}}),
          Plot.text(pts.filter((d) => [1998, 2016, 2023, 2024].includes(d.year) || d.year === pick), {x: "roni", y: "diff", text: (d) => String(d.year), dy: -10, fontSize: 12, fill: "#111", stroke: "white", strokeWidth: 3, paintOrder: "stroke"})]}),
  `Scatter chart, one dot for each of ${pts.length} years, ${pts[0].year} to ${pts.at(-1).year}. Across: the winter El Niño reading, °C. Up: °C above or below the warming trend. ${by("El Niño").length} El Niño, ${by("Neutral").length} neutral and ${by("La Niña").length} La Niña winters.${pick == null ? "" : ` Highlighted: ${pick}.`}`))
```

```js
const phases = ["El Niño", "Neutral", "La Niña"].map((p) => ({p, label: `${p} (${by(p).length})`, v: avg(p)}));
```

```js
resize((width) => describe(Plot.plot({width, title: "Average, by the winter's El Niño phase", height: 170, marginLeft: width < 500 ? 105 : 150, marginRight: 10,
  x: {label: "°C vs warming trend, average →", grid: true, domain: [-0.12, 0.12], ticks: width < 500 ? 5 : 8},
  y: {label: null, domain: phases.map((d) => d.label)},
  color: {domain: ["El Niño", "Neutral", "La Niña"], range: ["#d95f02", "#6b7280", "#1f77b4"]},
  marks: [Plot.ruleX([0]),
          Plot.barX(phases, {y: "label", x: "v", fill: "p"}),
          Plot.text(phases.filter((d) => d.v >= 0), {y: "label", x: "v", text: (d) => sg(d.v), textAnchor: "start", dx: 6, fontSize: 13}),
          Plot.text(phases.filter((d) => d.v < 0), {y: "label", x: "v", text: (d) => sg(d.v), textAnchor: "end", dx: -6, fontSize: 13})]}),
  `Three bars, average °C above or below the warming trend, by the winter's El Niño phase (number of years in brackets): ${phases.map((d) => `${d.label} ${sg(d.v)} °C`).join("; ")}.`))
```

<p class="foot">Reading the dots: a dot above the zero line is a year warmer than the straight-line trend, below is cooler. Dots right of +0.5 are El Niño winters and left of −0.5 are La Niña winters. The bars show the average for each group, and the number in brackets is how many years are in it.</p>

<div class="answer">In the ${by("El Niño").length} El Niño winters since ${pts[0].year}, the year ended on average <b>${Math.abs(avg("El Niño")).toFixed(2)} °C ${avg("El Niño") >= 0 ? "above" : "below"}</b> the warming trend. In the ${by("La Niña").length} La Niña winters it ended <b>${Math.abs(avg("La Niña")).toFixed(2)} °C ${avg("La Niña") >= 0 ? "above" : "below"}</b>. The gap, ${gap.toFixed(2)} °C, is about as much as ${(gap / slope).toFixed(0)} years of long-term warming (the trend here is ${(slope * 10).toFixed(2)} °C per decade). The winter's El Niño reading goes with about ${(r2 * 100).toFixed(0)}% of the year-to-year ups and downs around the trend.</div>

<p>${strong.length ? `The latest reading is ${lastR.season} ${lastR.year}: ${sg(lastR.roni_c)} °C (${lastR.enso_phase}${lastR.provisional ? ", provisional" : ""}). In the ${strong.length} past winters at or above +1.5 °C (${strong.map((d) => d.year).join(", ")}), the year ended on average ${Math.abs(mean(strong.map((d) => d.diff))).toFixed(2)} °C ${mean(strong.map((d) => d.diff)) >= 0 ? "above" : "below"} the trend. This describes the past and is not a forecast for any year.` : ""}</p>

${note({unit: "°C above or below a straight-line trend through the yearly global temperature", source: "NASA GISS (GISTEMP v4) for temperature, NOAA CPC (RONI) for El Niño", year: `${pts[0].year} to ${pts.at(-1).year}`,
  basis: `The trend is a straight line fitted by us through these ${pts.length} years, so it is our arithmetic, not NASA's. Each year is paired with the Dec–Feb reading at its start. Only one index and one pairing are tried; ${pts.length} years is a small sample, and other things (volcanoes, the solar cycle) also move the temperature.`})}
</div>

```js
const co2 = new Map(warming.co2_world.map((d) => [d.year, d.co2_gt]));
const grow = (ph) => mean(by(ph).filter((d) => co2.has(d.year - 1) && co2.has(d.year)).map((d) => (co2.get(d.year) / co2.get(d.year - 1) - 1) * 100));
```

<p><b>Does El Niño show up in CO₂?</b> This dashboard counts CO₂ per country and makes no El Niño adjustment. In the same years, world fossil CO₂ (fuel and cement, sum of countries, OWID) grew ${grow("El Niño").toFixed(1)}% a year after El Niño winters, ${grow("Neutral").toFixed(1)}% after neutral ones and ${grow("La Niña").toFixed(1)}% after La Niña ones. That is no clear pattern. With ${by("Neutral").length} to ${by("La Niña").length} years per group, and recessions and Covid in the mix, this data cannot say whether El Niño moves CO₂. The <a href="./decoupling">Decoupling page</a> uses trends over 2010–2024, not single years.</p>


## Where this connects to the dashboard

```js
const F4 = findings.rows.find((d) => d.finding_id === "F4" && d.window_start === 2010);
```

<div class="answer">The other pages ask who is cutting CO₂ while their economy grows. This page shows why that matters: the world has already warmed about ${last.anomaly_vs_1880_1900_c.toFixed(1)} °C in NASA's record, and on central estimates only ${F4.k} of ${F4.n_countries} countries cut fossil CO₂ fast enough for the average 1.5 °C path. Single years, El Niño ones included, can mislead, which is why the dashboard judges countries on trends over many years.
<ul class="links"><li><a href="./decoupling">Decoupling</a>: which countries grow while cutting CO₂</li><li><a href="./fastest-cutters">Fastest cutters</a>: who is cutting fastest, and how that compares with the 1.5 °C path</li><li><a href="./findings">Findings</a>: the eight main results in one place</li></ul></div>

## Sources and dates

<p class="foot">Sources for the hand-checked facts above, with their dates. The numbers in square brackets point here.</p>

<details class="more"><summary>Show all sources</summary>

1. Forster P.M. et al. (2026), Indicators of Global Climate Change 2025, *ESSD* 18, 3889–3933. doi:10.5194/essd-18-3889-2026
2. Copernicus C3S, "2025 was the third hottest year on record". https://climate.copernicus.eu/copernicus-2025-was-third-hottest-year-record
3. Copernicus C3S, November 2026 bulletin, 9 Dec 2026. https://climate.copernicus.eu/copernicus-november-2026-first-month-record-exceed-2degc-above-pre-industrial-levels
4. NOAA CPC, ENSO Diagnostic Discussion, 10 Dec 2026. https://www.cpc.ncep.noaa.gov/products/analysis_monitoring/enso_advisory/ensodisc.shtml
5. Global Carbon Budget 2026 press release, 10 Nov 2026. https://globalcarbonbudget.org/fossil-co2-emissions-decrease-in-2026/
6. UNEP, Emissions Gap Report 2026: *The Point of Return*, press release and report page, 21 Oct 2026. https://www.unep.org/en/news-and-stories/press-release/new-unep-report-lays-out-emission-cuts-needed-return-15degc · https://unep.org/en/publications/report/emissions-gap-report-2026
7. IPCC AR6 Synthesis Report (2023), SPM, Table SPM.1. doi:10.59327/IPCC/AR6-9789291691647.001
8. IPCC AR6 WGI (2021), SPM, B.1.1, Table SPM.1 and Figure SPM.6; A.1.2 for 2011–2020
9. IPCC AR6 WGI (2021), SPM, B.5.3
10. IPCC SR1.5 (2018), SPM, B.4.2
11. IPCC AR6 SYR (2023), SPM, A.2.2
12. Copernicus C3S, summer 2026 release, 2 Oct 2026. https://climate.copernicus.eu/copernicus-record-heat-stress-and-low-river-flows-marked-europes-2026-summer
13. Copernicus Marine, first-half 2026 release, 1 Jul 2026. https://marine.copernicus.eu/press/press-releases/persistent-ocean-warmth-and-expanding-marine-heatwaves-mark-first-half-2026
14. World Weather Attribution, 26 Jun 2026. https://worldweatherattribution.org/fossil-fuel-emissions-have-rapidly-worsened-european-heatwaves-in-just-a-few-decades · Full study (use of forecast data): https://hdl.handle.net/10044/1/130926 · Rapid studies are published before peer review: https://www.worldweatherattribution.org/faqs/
15. IPCC AR6 WGIII (2022), SPM, B.3.5
16. IPCC AR6 WGIII (2022), SPM, B.4.1
17. Ember, Global Electricity Review 2026, 21 Apr 2026. https://ember-energy.org/latest-insights/global-electricity-review-2026/
18. Vogel & Hickel (2023), *Lancet Planet. Health* 7(9). doi:10.1016/S2542-5196(23)00174-2

</details>
