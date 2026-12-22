// @ts-nocheck -- generated from the approved design under its JS runtime contract; not hand-written TypeScript.
/* eslint-disable @typescript-eslint/no-unused-vars */
import React from "react";

import * as UI from "@/lib/ui";
import { Icons } from "@/lib/icons";
import { brand } from "@/lib/brand";
import { useNavigate } from "@/lib/navigate";

const { Switch } = UI;

const { Button, Label, Select } = UI;
const { Check, X, ChevronRight, ChevronLeft, ArrowLeft, AlertCircle, Clock, FileText, User } =
  Icons;

const LINE = "color-mix(in srgb, var(--brand-fg) 16%, transparent)";
const MUTED = "var(--brand-fg-muted)";
const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
const fmt = (iso) => {
  const [y, m, d] = iso.split("-");
  return MONTHS[+m - 1] + " " + +d + ", " + y;
};
const TAG = { R: "Record", C: "Insurance claim", Y: "You told us" };
const E = (r, d, t, dt, g, src, c, la) => ({ r, d, t, dt, g: TAG[g], src, c: c || [], la: !!la });

const CRIT = [
  {
    code: "A1",
    fw: "ASAS referral",
    label: "Back pain for 3+ months, onset before age 45",
    pts: 0,
  },
  {
    code: "A2",
    fw: "ASAS referral",
    label: "At least one flag: inflammatory back pain, HLA-B27 or sacroiliitis on imaging",
    pts: 0,
  },
  { code: "S1", fw: "SPARTAN", label: "Inflammatory back pain", pts: 1 },
  { code: "S3", fw: "SPARTAN", label: "Uveitis history", pts: 1 },
  { code: "S4", fw: "SPARTAN", label: "Response to NSAIDs", pts: 1 },
  { code: "S5", fw: "SPARTAN", label: "Family history of psoriasis", pts: 1 },
  { code: "S6", fw: "SPARTAN", label: "HLA-B27 positive", pts: 1 },
  { code: "S7", fw: "SPARTAN", label: "Raised CRP", pts: 1 },
  { code: "S8", fw: "SPARTAN", label: "Sacroiliitis on imaging", pts: 2 },
];
const MAXP = 8;
const STATUS = { m: "Met", n: "Not met", x: "Missing data" };

const PATS = [
  {
    key: "marcus",
    name: "Marcus",
    id: "synth-hero-01",
    age: 29,
    sex: "Male",
    tier: "High",
    months: 96,
    providers: 4,
    reason:
      "Back pain since age 22 with inflammatory features, HLA-B27 positive, sacroiliitis on MRI and two uveitis episodes. Consider axSpA.",
    crit: "mmmmmxmmm",
    ev: [
      E(1, "for", "HLA-B27 positive", "2025-02-11", "R", "Lab result, HLA-B27 (LOINC 26036-4)", [
        "S6",
      ]),
      E(
        2,
        "for",
        "Bilateral sacroiliitis on SI-joint MRI",
        "2025-06-03",
        "R",
        "Radiology report, MRI sacroiliac joints",
        ["S8"],
      ),
      E(
        3,
        "for",
        "Two uveitis episodes, 16 months apart",
        "2024-09-18",
        "C",
        "Eye clinic claim, H20.0x",
        ["S3"],
      ),
      E(
        4,
        "for",
        "Back pain since age 22, night pain that eases with movement",
        "2019-11-05",
        "R",
        "Primary care note",
        ["A1", "S1"],
      ),
      E(5, "for", "CRP raised at 14 mg/L", "2025-02-11", "R", "Lab result, CRP (LOINC 1988-5)", [
        "S7",
      ]),
      E(
        6,
        "for",
        "Pain relief within two days of naproxen",
        "2022-01-20",
        "R",
        "Orthopedics note",
        ["S4"],
      ),
    ],
    findings: [{ t: "Sacroiliitis, both sides" }, { t: "Bone marrow edema" }],
    labels: [],
    work: [
      [
        "Repeat CRP and ESR",
        "Her last CRP was 14 mg/L in February. A repeat shows whether inflammation persists.",
      ],
      [
        "Rheumatology referral",
        "Young-onset back pain, HLA-B27 and sacroiliitis on MRI meet the ASAS referral criterion.",
      ],
      [
        "Rheumatology read of the MRI report",
        "Confirms whether the sacroiliitis finding is active or structural.",
      ],
    ],
  },
  {
    key: "priya",
    name: "Priya",
    id: "synth-hero-02",
    age: 34,
    sex: "Female",
    tier: "Moderate",
    months: 84,
    providers: 5,
    reason:
      "Heel pain and morning stiffness that respond to NSAIDs, with family psoriasis. The fibromyalgia and anxiety labels may not explain this pattern.",
    caveat: "A negative HLA-B27 and a normal CRP do not rule out axSpA.",
    crit: "mxmnmmnnx",
    ev: [
      E(1, "for", "Heel pain eases with ibuprofen", "2024-08-19", "R", "Podiatry note", ["S4"]),
      E(
        2,
        "for",
        "Morning stiffness lasting over 30 minutes",
        "2025-10-02",
        "Y",
        "Pre-loaded intake answers",
        ["S1"],
      ),
      E(3, "for", "Mother has psoriasis", "2025-10-02", "Y", "Pre-loaded intake answers", ["S5"]),
      E(
        4,
        "for",
        "Back pain for five years, started at age 29",
        "2021-06-14",
        "R",
        "Primary care note",
        ["A1"],
      ),
      E(
        5,
        "against",
        "HLA-B27 negative",
        "2025-03-04",
        "R",
        "Lab result, HLA-B27 (LOINC 26036-4)",
        ["S6"],
      ),
      E(6, "against", "CRP normal at 2 mg/L", "2025-03-04", "R", "Lab result, CRP (LOINC 1988-5)", [
        "S7",
      ]),
      E(
        7,
        "for",
        "Six heel pain visits in three years",
        "2025-07-22",
        "C",
        "Podiatry and urgent care claims",
      ),
    ],
    labels: [
      {
        l: "Fibromyalgia",
        dt: "2023-05-09",
        g: "Record",
        src: "Primary care problem list",
        ex: "Heel pain at the tendon attachment, a clear NSAID response and a family history of psoriasis are less typical of fibromyalgia alone.",
      },
      {
        l: "Anxiety",
        dt: "2022-11-30",
        g: "Insurance claim",
        src: "Behavioral health claim, F41.9",
        ex: "Anxiety can follow long-standing pain. It does not account for the heel pain or the morning stiffness.",
      },
    ],
    work: [
      [
        "SI-joint MRI",
        "No sacroiliac imaging has been done, so the imaging criterion cannot be assessed.",
      ],
      [
        "Repeat CRP and ESR during a flare",
        "Her normal CRP was drawn between flares and may understate inflammation.",
      ],
      [
        "Rheumatology review of the fibromyalgia label",
        "Heel pain, NSAID response and family psoriasis give a reason to reassess it.",
      ],
    ],
  },
  {
    key: "hannah",
    name: "Hannah",
    id: "synth-hero-03",
    age: 31,
    sex: "Female",
    tier: "Moderate",
    months: 70,
    providers: 3,
    reason:
      "HLA-B27 positive with buttock pain and MRI edema, but onset after delivery and iliac-side-only sclerosis fit another pattern. Consider axSpA, with osteitis condensans ilii as the alternative.",
    alt: "Pattern consistent with osteitis condensans ilii",
    altNote:
      "Sclerosis confined to the iliac side, no erosions, a normal CRP and onset after delivery. ASAS-style rules still fire, so the case stays Moderate.",
    crit: "mmnnxmmnn",
    ev: [
      E(1, "for", "HLA-B27 positive", "2025-09-12", "R", "Lab result, HLA-B27 (LOINC 26036-4)", [
        "S6",
      ]),
      E(2, "for", "Buttock pain for five months", "2025-07-08", "R", "Primary care note", ["A1"]),
      E(
        3,
        "for",
        "Bone marrow edema on SI-joint MRI",
        "2025-10-21",
        "R",
        "Radiology report, MRI sacroiliac joints",
      ),
      E(
        4,
        "against",
        "Pain began four months after delivery",
        "2025-07-08",
        "R",
        "Primary care note",
        [],
        1,
      ),
      E(
        5,
        "against",
        "Sclerosis on the iliac side only",
        "2025-10-21",
        "R",
        "Radiology report, MRI sacroiliac joints",
        ["S8"],
        1,
      ),
      E(
        6,
        "against",
        "No erosions on MRI",
        "2025-10-21",
        "R",
        "Radiology report, MRI sacroiliac joints",
        [],
        1,
      ),
      E(
        7,
        "against",
        "CRP normal at 3 mg/L",
        "2025-09-12",
        "R",
        "Lab result, CRP (LOINC 1988-5)",
        ["S7"],
        1,
      ),
      E(8, "for", "Father has psoriasis", "2025-09-12", "Y", "Pre-loaded intake answers", ["S5"]),
    ],
    findings: [
      { t: "Sclerosis, iliac side only" },
      { t: "Bone marrow edema, iliac side" },
      { t: "Erosions", neg: true },
    ],
    labels: [
      {
        l: "Postpartum back pain",
        dt: "2025-07-08",
        g: "Record",
        src: "Primary care problem list",
        ex: "Onset four months after delivery makes a mechanical or postpartum cause plausible. It may explain the pain without axSpA.",
      },
    ],
    work: [
      [
        "Rheumatology review of the SI-joint MRI",
        "HLA-B27 and buttock pain fire the ASAS-style rule, but the imaging pattern is one-sided.",
      ],
      [
        "Radiology second read",
        "Asks whether the iliac-side sclerosis fits osteitis condensans ilii.",
      ],
      [
        "Repeat CRP if pain lasts past a year after delivery",
        "Her CRP was normal once. A repeat helps separate postpartum pain from inflammatory disease.",
      ],
    ],
    note: "No treatment change is suggested at this stage.",
  },
  {
    key: "maya",
    name: "Maya",
    id: "synth-hero-04",
    age: 38,
    sex: "Female",
    tier: "High",
    months: 60,
    providers: 3,
    reason:
      "Two uveitis episodes in 17 months and patient-reported back stiffness. Her back care was cash-pay chiropractic, so claims show none of it. Consider axSpA.",
    crit: "mmmmmxxxx",
    ev: [
      E(
        1,
        "for",
        "Anterior uveitis, second episode",
        "2025-08-26",
        "C",
        "Eye clinic claim, H20.0x",
        ["S3"],
      ),
      E(
        2,
        "for",
        "Anterior uveitis, first episode",
        "2024-03-11",
        "C",
        "Eye clinic claim, H20.0x",
        ["S3"],
      ),
      E(
        3,
        "for",
        "Morning back stiffness for four years",
        "2025-11-04",
        "Y",
        "Pre-loaded intake answers",
        ["A1", "S1"],
      ),
      E(
        4,
        "for",
        "Back pain eases with ibuprofen",
        "2025-11-04",
        "Y",
        "Pre-loaded intake answers",
        ["S4"],
      ),
      E(
        5,
        "for",
        "Monthly chiropractic care, paid out of pocket",
        "2025-11-04",
        "Y",
        "Pre-loaded intake answers",
      ),
    ],
    labels: [],
    work: [
      [
        "HLA-B27 and CRP",
        "Neither is on file, and both would test the picture her eye history suggests.",
      ],
      ["SI-joint MRI", "Her back care never reached claims, so no imaging is reachable."],
      [
        "Rheumatology referral",
        "Recurrent uveitis plus inflammatory-type stiffness are reasons to ask a specialist.",
      ],
    ],
  },
  {
    key: "luis",
    name: "Luis",
    id: "synth-hero-05",
    age: 27,
    sex: "Male",
    tier: "Insufficient history",
    months: 10,
    providers: 2,
    reason:
      "Only 10 months of records are reachable, so a tier would be a guess. This is not a Low.",
    crit: "xxmxxxxxx",
    ev: [
      E(
        1,
        "for",
        "Night back pain that eases with movement",
        "2026-05-22",
        "R",
        "Primary care note",
        ["S1"],
      ),
      E(2, "for", "Visit for low back pain", "2026-03-09", "C", "Urgent care claim"),
      E(3, "for", "Naproxen filled twice", "2026-05-22", "C", "Pharmacy claim"),
    ],
    labels: [],
    need: [
      "Patient intake with back pain onset, duration and morning stiffness",
      "Records from before March 2026, including earlier primary care",
      "Pharmacy history older than 10 months",
      "CRP and HLA-B27 results, if any exist elsewhere",
    ],
    work: [
      [
        "Collect the intake and older records first",
        "Back pain duration cannot be judged until its onset is known.",
      ],
      ["CRP and ESR", "No inflammation markers are on file."],
      [
        "Revisit once 12 months of history are reachable",
        "The 3-month and under-45 criteria need an earlier start date.",
      ],
    ],
  },
  {
    key: "dana",
    name: "Dana",
    id: "synth-hero-06",
    age: 41,
    sex: "Female",
    tier: "Low",
    months: 88,
    providers: 6,
    reason:
      "Widespread pain, poor sleep and 31 visits in four years fit a fibromyalgia pattern. Normal labs and no NSAID response count against axSpA.",
    alt: "Pattern consistent with fibromyalgia",
    altNote:
      "Widespread pain, poor sleep, normal inflammation markers and no NSAID response. Each counter-evidence item below links to its source.",
    crit: "mxnnnxxnn",
    ev: [
      E(
        1,
        "against",
        "No relief from two NSAID courses",
        "2025-04-15",
        "R",
        "Primary care note",
        ["S4"],
        1,
      ),
      E(
        2,
        "against",
        "CRP and ESR both normal",
        "2025-06-03",
        "R",
        "Lab results (LOINC 1988-5, 4537-7)",
        ["S7"],
        1,
      ),
      E(
        3,
        "against",
        "Widespread pain with poor sleep",
        "2024-11-12",
        "R",
        "Primary care note",
        [],
        1,
      ),
      E(
        4,
        "against",
        "Lumbar spine X-ray without sacroiliitis",
        "2023-07-18",
        "R",
        "Radiology report",
        ["S8"],
        1,
      ),
      E(5, "for", "Low back pain for six years", "2021-02-10", "R", "Primary care note", ["A1"]),
    ],
    labels: [
      {
        l: "Fibromyalgia",
        dt: "2022-03-14",
        g: "Record",
        src: "Primary care problem list",
        ex: "Widespread pain and poor sleep fit this label, and the record so far does not contradict it. It may explain her symptoms.",
      },
    ],
    work: [
      [
        "Repeat CRP and HLA-B27 if the pain pattern changes",
        "Labs are normal now and HLA-B27 was never tested.",
      ],
      [
        "SI-joint MRI only if inflammatory back pain appears",
        "No inflammatory features are documented, so imaging is unlikely to help yet.",
      ],
      [
        "No axSpA referral suggested now",
        "NSAIDs did not help and inflammation markers are normal.",
      ],
    ],
  },
];

const VIEWERS = [
  { key: "patel", label: "Dr. Patel, PCP" },
  { key: "chen", label: "Dr. Chen, rheumatologist" },
  { key: "patient", label: "Marcus, patient persona" },
];

const Tag = ({ g }) => (
  <span
    className="inline-flex items-center rounded-full px-3 text-[13px] leading-6"
    style={{ border: "1px solid " + MUTED }}
  >
    {g}
  </span>
);

const Panel = ({ id, title, className, children }) => (
  <section
    aria-labelledby={id}
    className={"rounded-[40px] p-6 " + (className || "")}
    style={{ border: "1px solid " + LINE, animation: "dx-in 300ms ease both" }}
  >
    <h2 id={id} className="mb-4 text-[15px] font-semibold">
      {title}
    </h2>
    {children}
  </section>
);

const Skel = ({ h, w }) => (
  <div
    className="rounded-full"
    style={{
      height: h || 16,
      width: w || "100%",
      background: LINE,
      animation: "dx-pulse 500ms ease-in-out infinite alternate",
    }}
  />
);

const SourceBtn = ({ label, children }) => (
  <Button
    size="sm"
    variant="ghost"
    className="min-h-[44px] rounded-full"
    aria-label={label}
    onClick={() => navigate("timeline")}
  >
    {children}
    <ChevronRight size={14} aria-hidden="true" />
  </Button>
);

const EvRow = ({ e, ranked }) => (
  <li
    className="flex flex-wrap items-start justify-between gap-3 py-3"
    style={{ borderTop: "1px solid " + LINE }}
  >
    <div className="flex flex-1 gap-3" style={{ minWidth: 200 }}>
      {ranked ? (
        <span
          className="w-6 text-[15px] font-semibold"
          style={{ fontVariantNumeric: "tabular-nums" }}
        >
          <span className="sr-only">Rank </span>
          {e.r}
        </span>
      ) : null}
      <div>
        <p className="text-[15px]">{e.t}</p>
        <p className="text-[13px]" style={{ color: MUTED }}>
          {e.src}
        </p>
      </div>
    </div>
    <div className="flex flex-wrap items-center gap-2">
      {ranked ? (
        <span
          className="inline-flex items-center rounded-full px-3 text-[13px] leading-6"
          style={
            e.d === "for"
              ? {
                  background: "var(--brand-fg)",
                  color: "var(--brand-bg)",
                  border: "1px solid var(--brand-fg)",
                }
              : { border: "1px dashed var(--brand-fg)" }
          }
        >
          {e.d === "for" ? "For axSpA" : "Against"}
        </span>
      ) : null}
      <span className="text-[13px]" style={{ fontVariantNumeric: "tabular-nums" }}>
        {fmt(e.dt)}
      </span>
      <Tag g={e.g} />
      <SourceBtn label={"View source for " + e.t + " in the timeline"}>View source</SourceBtn>
    </div>
  </li>
);

const StatusPill = ({ s }) => {
  const st =
    s === "m"
      ? {
          background: "var(--brand-fg)",
          color: "var(--brand-bg)",
          border: "1px solid var(--brand-fg)",
        }
      : s === "n"
        ? { border: "1px solid var(--brand-fg)" }
        : { border: "1px dashed var(--brand-fg)" };
  const Ic = s === "m" ? Check : s === "n" ? X : AlertCircle;
  return (
    <span
      className="inline-flex items-center gap-2 rounded-full px-3 text-[13px] leading-6"
      style={st}
    >
      <Ic size={14} aria-hidden="true" />
      {STATUS[s]}
    </span>
  );
};

export default function Screen() {
  const navigate = useNavigate();
  const [pid, setPid] = React.useState("marcus");
  const [viewer, setViewer] = React.useState("patel");
  const [loading, setLoading] = React.useState(true);
  const [gapsOnly, setGapsOnly] = React.useState(false);

  React.useEffect(() => {
    setLoading(true);
    const t = setTimeout(() => setLoading(false), 500);
    return () => clearTimeout(t);
  }, [pid]);

  const p = PATS.find((x) => x.key === pid);
  const denied = viewer === "patient";
  const viewerLabel = VIEWERS.find((v) => v.key === viewer).label;
  const dark = p.tier === "High";
  const mu = dark ? "color-mix(in srgb, var(--brand-bg) 80%, transparent)" : MUTED;
  const heroStyle = {
    background: dark ? brand.primaryColor : "var(--brand-bg)",
    color: dark ? "var(--brand-bg)" : "var(--brand-fg)",
    border:
      p.tier === "Insufficient history"
        ? "1px dashed var(--brand-fg-muted)"
        : p.tier === "Low"
          ? "1px solid " + LINE
          : "1px solid " + brand.primaryColor,
    animation: "dx-in 300ms ease both",
  };
  const pillStyle = dark
    ? {
        background: "var(--brand-bg)",
        color: brand.primaryColor,
        border: "1px solid var(--brand-bg)",
      }
    : p.tier === "Moderate"
      ? { border: "1px solid " + brand.primaryColor }
      : p.tier === "Low"
        ? { border: "1px solid " + MUTED, color: MUTED }
        : { border: "1px dashed var(--brand-fg)" };
  const TierIcon = dark ? AlertCircle : p.tier === "Insufficient history" ? Clock : null;

  const pts = CRIT.reduce((s, c, i) => s + (p.crit[i] === "m" ? c.pts : 0), 0);
  const asas =
    p.crit[0] === "m" && p.crit[1] === "m"
      ? "Met"
      : p.crit.slice(0, 2).includes("x")
        ? "Missing data"
        : "Not met";
  const top5 = p.ev.slice(0, 5);
  const fors = p.ev.filter((e) => e.d === "for");
  const againsts = p.ev.filter((e) => e.d === "against");
  const lookalike = p.ev.filter((e) => e.la);
  const rows = CRIT.map((c, i) => {
    const s = p.crit[i];
    const src =
      c.code === "A2"
        ? s === "m"
          ? p.ev.find((e) => e.d === "for" && e.c.some((k) => ["S1", "S6", "S8"].includes(k)))
          : null
        : p.ev.find((e) => e.c.includes(c.code));
    return { ...c, s, src };
  }).filter((r) => !gapsOnly || r.s !== "m");

  return (
    <div
      className="dx mx-auto w-full max-w-[1440px] px-4 py-6 text-[15px] md:px-10 md:py-10"
      style={{
        fontFamily: brand.fontBody,
        color: "var(--brand-fg)",
        background: "var(--brand-bg)",
      }}
    >
      <style>{`
        @keyframes dx-in { from { opacity: 0; transform: translateY(8px); } to { opacity: 1; transform: none; } }
        @keyframes dx-pulse { from { opacity: 0.4; } to { opacity: 1; } }
        .dx button:focus-visible, .dx select:focus-visible, .dx input:focus-visible { outline: 2px solid var(--brand-fg); outline-offset: 2px; }
        @media (prefers-reduced-motion: reduce) { .dx *, .dx *::before { animation: none !important; transition: none !important; } }
      `}</style>

      <button
        type="button"
        onClick={() => navigate("patients")}
        className="mb-4 inline-flex min-h-[44px] items-center gap-2 rounded-full pr-4 text-[15px] transition-opacity duration-[180ms] hover:opacity-70"
        style={{ color: MUTED }}
      >
        <ArrowLeft size={16} aria-hidden="true" />
        Back to patient list
      </button>

      <header className="mb-6 flex flex-wrap items-end justify-between gap-4">
        <div style={{ maxWidth: 640 }}>
          <h1 className="text-[28px] font-semibold" style={{ fontFamily: brand.fontHeading }}>
            Case summary
          </h1>
          <p className="mt-2 text-[15px]" style={{ color: MUTED }}>
            One page for a short visit. It says consider axSpA and why. It is not a diagnosis.
          </p>
        </div>
        <div className="flex flex-wrap items-end gap-4">
          <div className="flex flex-col gap-2">
            <Label htmlFor="viewer" className="text-[13px]">
              Viewing as
            </Label>
            <Select
              id="viewer"
              value={viewer}
              onChange={(e) => setViewer(e.target.value)}
              className="min-h-[44px] rounded-[40px] px-4 text-[15px]"
            >
              {VIEWERS.map((v) => (
                <option key={v.key} value={v.key}>
                  {v.label}
                </option>
              ))}
            </Select>
          </div>
          {!denied ? (
            <Button className="min-h-[44px] rounded-full px-6" onClick={() => navigate("timeline")}>
              Open health story timeline
            </Button>
          ) : null}
        </div>
      </header>

      {denied ? (
        <section
          aria-labelledby="denied"
          role="alert"
          className="rounded-[40px] p-10"
          style={{ border: "1px dashed " + MUTED, animation: "dx-in 300ms ease both" }}
        >
          <AlertCircle size={24} aria-hidden="true" />
          <h2 id="denied" className="mt-4 text-[24px] font-semibold">
            Case pages are closed to patient personas
          </h2>
          <p className="mt-2" style={{ color: MUTED, maxWidth: 560 }}>
            You are viewing as Marcus, a patient persona. Patient personas can open their own health
            story only. To read a case, switch persona to Dr. Patel or Dr. Chen.
          </p>
          <div className="mt-6 flex flex-wrap gap-3">
            <Button
              className="min-h-[44px] rounded-full px-6"
              onClick={() => navigate("persona-picker")}
            >
              Switch persona
            </Button>
            <Button
              variant="secondary"
              className="min-h-[44px] rounded-full px-6"
              onClick={() => navigate("timeline")}
            >
              Open my health story
            </Button>
          </div>
        </section>
      ) : (
        <>
          <div role="group" aria-label="Choose a patient" className="mb-6 flex flex-wrap gap-2">
            {PATS.map((x) => {
              const on = x.key === pid;
              return (
                <button
                  key={x.key}
                  type="button"
                  aria-pressed={on}
                  onClick={() => setPid(x.key)}
                  className="inline-flex min-h-[44px] items-center gap-2 rounded-full px-4 text-[15px] transition-opacity duration-[180ms] hover:opacity-80"
                  style={
                    on
                      ? {
                          background: brand.primaryColor,
                          color: "var(--brand-bg)",
                          border: "1px solid " + brand.primaryColor,
                        }
                      : { border: "1px solid " + MUTED }
                  }
                >
                  {on ? (
                    <Check size={14} aria-hidden="true" />
                  ) : (
                    <User size={14} aria-hidden="true" />
                  )}
                  {x.name}
                </button>
              );
            })}
          </div>

          {loading ? (
            <div role="status" aria-busy="true" className="grid gap-6 lg:grid-cols-3">
              <span className="sr-only">Loading the case for {p.name}</span>
              {[2, 1, 2, 1].map((span, i) => (
                <div
                  key={i}
                  className={
                    "flex flex-col gap-4 rounded-[40px] p-6 " + (span === 2 ? "lg:col-span-2" : "")
                  }
                  style={{ border: "1px solid " + LINE }}
                >
                  <Skel h={24} w="30%" />
                  <Skel h={24} />
                  <Skel h={24} w="80%" />
                  <Skel h={16} w="60%" />
                </div>
              ))}
            </div>
          ) : (
            <div key={pid} className="grid gap-6 lg:grid-cols-3">
              <section
                aria-labelledby="hero"
                className="rounded-[40px] p-6 lg:col-span-2 md:p-10"
                style={heroStyle}
              >
                <h2 id="hero" className="sr-only">
                  Risk tier and reason
                </h2>
                <div className="flex flex-wrap items-center gap-3">
                  <span
                    className="inline-flex items-center gap-2 rounded-full px-4 text-[15px] font-semibold leading-8"
                    style={pillStyle}
                  >
                    {TierIcon ? <TierIcon size={16} aria-hidden="true" /> : null}
                    {p.tier}
                  </span>
                  <span className="text-[15px]" style={{ color: mu }}>
                    {p.name}, {p.id}, {p.age} years, {p.sex}
                  </span>
                </div>
                <p className="mt-6 text-[24px] font-semibold" style={{ lineHeight: 1.3 }}>
                  {p.reason}
                </p>
                {p.caveat ? <p className="mt-4 text-[15px]">{p.caveat}</p> : null}
                {p.alt ? (
                  <p className="mt-4 text-[15px]">
                    <span className="font-semibold">Alternative named: </span>
                    {p.alt}
                  </p>
                ) : null}
                <p className="mt-6 text-[13px]" style={{ color: mu }}>
                  {p.tier === "Insufficient history"
                    ? "Shown as its own status, never as Low. See what we need below."
                    : "The tier is shown with its reasons and is visible on clinician screens only."}
                </p>
              </section>

              <Panel id="facts" title="Case facts">
                <dl
                  className="grid grid-cols-2 gap-3 text-[15px]"
                  style={{ fontVariantNumeric: "tabular-nums" }}
                >
                  <dt style={{ color: MUTED }}>History reachable</dt>
                  <dd>{p.months} months</dd>
                  <dt style={{ color: MUTED }}>Providers seen</dt>
                  <dd>{p.providers}</dd>
                  <dt style={{ color: MUTED }}>Data</dt>
                  <dd>Synthetic only</dd>
                  <dt style={{ color: MUTED }}>ASAS-style referral</dt>
                  <dd>
                    {asas}
                    {asas === "Met"
                      ? CRIT.slice(0, 2).map((c, i) => {
                          const ev =
                            i === 0
                              ? p.ev.find((e) => e.c.includes("A1"))
                              : p.ev.find(
                                  (e) =>
                                    e.d === "for" &&
                                    e.c.some((k) => ["S1", "S6", "S8"].includes(k)),
                                );
                          return ev ? (
                            <span
                              key={c.code}
                              className="block text-[13px]"
                              style={{ color: MUTED }}
                            >
                              {"Cites: " + ev.t + " (" + ev.src + ")"}
                            </span>
                          ) : null;
                        })
                      : null}
                  </dd>
                </dl>
                <p
                  className="mb-3 mt-6 text-[15px] font-semibold"
                  style={{ fontVariantNumeric: "tabular-nums" }}
                >
                  SPARTAN-style points: {pts} of {MAXP}
                </p>
                <div aria-hidden="true">
                  <div className="flex gap-2">
                    {Array.from({ length: MAXP }).map((_, i) => (
                      <span
                        key={i}
                        className="h-3 flex-1 rounded-full"
                        style={{
                          background: i < pts ? brand.primaryColor : "transparent",
                          border: "1px solid " + (i < pts ? brand.primaryColor : MUTED),
                        }}
                      />
                    ))}
                  </div>
                  <div className="mt-2 flex gap-2">
                    {Array.from({ length: MAXP }).map((_, i) => (
                      <span
                        key={i}
                        className="flex-1 text-center text-[13px]"
                        style={{ color: MUTED }}
                      >
                        {i === 2 ? "3" : ""}
                      </span>
                    ))}
                  </div>
                </div>
                <p className="mt-2 text-[13px]" style={{ color: MUTED }}>
                  The referral threshold is 3 points.{" "}
                  {pts >= 3
                    ? "This case is at or above it."
                    : "This case is below it" +
                      (p.tier === "Insufficient history"
                        ? ", and most criteria cannot be assessed yet."
                        : ".")}
                </p>
              </Panel>

              <Panel id="top5" title="Top evidence, ranked" className="lg:col-span-2">
                <ul>
                  {top5.map((e) => (
                    <EvRow key={e.r} e={e} ranked />
                  ))}
                </ul>
                {p.ev.length < 5 ? (
                  <p className="mt-3 text-[13px]" style={{ color: MUTED }}>
                    Only {p.ev.length} evidence items exist in the reachable records. Nothing was
                    added to fill the list.
                  </p>
                ) : null}
              </Panel>

              <Panel id="work" title="Suggested workup">
                <p className="mb-2 text-[13px]" style={{ color: MUTED }}>
                  For the clinician to consider. This screen does not order, schedule or bill
                  anything.
                </p>
                <ol>
                  {p.work.map((w, i) => (
                    <li
                      key={w[0]}
                      className="flex gap-3 py-3"
                      style={{ borderTop: "1px solid " + LINE }}
                    >
                      <span
                        className="w-6 font-semibold"
                        style={{ fontVariantNumeric: "tabular-nums" }}
                      >
                        {i + 1}
                      </span>
                      <div>
                        <p className="font-semibold">{w[0]}</p>
                        <p style={{ color: MUTED }}>{w[1]}</p>
                      </div>
                    </li>
                  ))}
                </ol>
                {p.note ? <p className="mt-2 text-[15px] font-semibold">{p.note}</p> : null}
              </Panel>

              <Panel id="for" title="Evidence for axSpA">
                {fors.length ? (
                  <ul>
                    {fors.map((e) => (
                      <EvRow key={e.r} e={e} />
                    ))}
                  </ul>
                ) : (
                  <p style={{ color: MUTED }}>
                    No evidence for axSpA was found in the reachable records.
                  </p>
                )}
              </Panel>

              <Panel id="against" title="Evidence against axSpA">
                {againsts.length ? (
                  <ul>
                    {againsts.map((e) => (
                      <EvRow key={e.r} e={e} />
                    ))}
                  </ul>
                ) : (
                  <p style={{ color: MUTED }}>
                    None was found in the reachable records. That reflects what is reachable, not a
                    clean bill.
                  </p>
                )}
              </Panel>

              <Panel id="labels" title="Conflicting labels">
                {p.labels.length ? (
                  <ul>
                    {p.labels.map((l) => (
                      <li key={l.l} className="py-3" style={{ borderTop: "1px solid " + LINE }}>
                        <div className="flex flex-wrap items-center gap-2">
                          <span className="font-semibold">{l.l}</span>
                          <span
                            className="text-[13px]"
                            style={{ fontVariantNumeric: "tabular-nums" }}
                          >
                            {fmt(l.dt)}
                          </span>
                          <Tag g={l.g} />
                        </div>
                        <p className="text-[13px]" style={{ color: MUTED }}>
                          {l.src}
                        </p>
                        <p className="mt-2">{l.ex}</p>
                        <SourceBtn label={"View source for the " + l.l + " label in the timeline"}>
                          View source
                        </SourceBtn>
                      </li>
                    ))}
                  </ul>
                ) : (
                  <p style={{ color: MUTED }}>
                    No labels in the record conflict with this picture.
                  </p>
                )}
              </Panel>

              <Panel id="criteria" title="ASAS and SPARTAN criteria" className="lg:col-span-2">
                <div className="mb-2 flex flex-wrap items-center justify-between gap-3">
                  <p className="text-[13px]" style={{ color: MUTED }}>
                    Codes are starting points pending clinical review. Missing data is never counted
                    as not met.
                  </p>
                  <label className="inline-flex min-h-[44px] items-center gap-2 text-[15px]">
                    <input
                      type="checkbox"
                      checked={gapsOnly}
                      onChange={(e) => setGapsOnly(e.target.checked)}
                      style={{ accentColor: brand.primaryColor, width: 20, height: 20 }}
                    />
                    Show only gaps
                  </label>
                </div>
                {rows.length ? (
                  <ul>
                    {rows.map((r) => (
                      <li
                        key={r.code}
                        className="flex flex-wrap items-center justify-between gap-3 py-3"
                        style={{ borderTop: "1px solid " + LINE }}
                      >
                        <div className="flex-1" style={{ minWidth: 200 }}>
                          <p>{r.label}</p>
                          <p
                            className="text-[13px]"
                            style={{ color: MUTED, fontVariantNumeric: "tabular-nums" }}
                          >
                            {r.fw}
                            {r.pts ? ", " + r.pts + (r.pts > 1 ? " points" : " point") : ""}
                          </p>
                        </div>
                        <div className="flex flex-wrap items-center gap-2">
                          <StatusPill s={r.s} />
                          {r.src ? (
                            <SourceBtn label={"View source for " + r.label + " in the timeline"}>
                              {fmt(r.src.dt)}, {r.src.g}
                            </SourceBtn>
                          ) : (
                            <span className="text-[13px]" style={{ color: MUTED }}>
                              {r.s === "x" ? "Data not reachable" : "Checked in reachable records"}
                            </span>
                          )}
                        </div>
                      </li>
                    ))}
                  </ul>
                ) : (
                  <p className="py-3" style={{ color: MUTED }}>
                    Every criterion is met. Nothing is missing or unmet.
                  </p>
                )}
              </Panel>

              {p.tier === "Insufficient history" ? (
                <Panel id="need" title="What we need">
                  <p className="mb-2" style={{ color: MUTED }}>
                    These would let the rules give a real tier for {p.name}.
                  </p>
                  <ul>
                    {p.need.map((n) => (
                      <li
                        key={n}
                        className="flex gap-3 py-3"
                        style={{ borderTop: "1px solid " + LINE }}
                      >
                        <Clock size={16} aria-hidden="true" className="mt-1 shrink-0" />
                        <span>{n}</span>
                      </li>
                    ))}
                  </ul>
                </Panel>
              ) : (
                <Panel id="look" title="Look-alike check">
                  {p.alt ? (
                    <>
                      <p className="font-semibold">{p.alt}</p>
                      <p className="mb-2 mt-2" style={{ color: MUTED }}>
                        {p.altNote}
                      </p>
                      <ul>
                        {lookalike.map((e) => (
                          <EvRow key={e.r} e={e} />
                        ))}
                      </ul>
                    </>
                  ) : (
                    <p style={{ color: MUTED }}>
                      No look-alike pattern was found. The rules checked for osteitis condensans
                      ilii and fibromyalgia.
                    </p>
                  )}
                  {p.findings ? (
                    <div className="mt-4">
                      <p className="mb-2 text-[13px]" style={{ color: MUTED }}>
                        Picked up from the imaging report by rules
                      </p>
                      <ul className="flex flex-wrap gap-2">
                        {p.findings.map((f) => (
                          <li
                            key={f.t}
                            className="inline-flex items-center gap-2 rounded-full px-3 text-[13px] leading-6"
                            style={{
                              border: "1px " + (f.neg ? "dashed" : "solid") + " var(--brand-fg)",
                            }}
                          >
                            <FileText size={14} aria-hidden="true" />
                            {f.t}
                            {f.neg ? ": none (negated)" : ""}
                          </li>
                        ))}
                      </ul>
                    </div>
                  ) : null}
                </Panel>
              )}
            </div>
          )}
        </>
      )}

      <footer
        className="mt-10 flex flex-wrap items-center justify-between gap-4 pt-6"
        style={{ borderTop: "1px solid " + LINE }}
      >
        <p className="text-[13px]" style={{ color: MUTED, maxWidth: 720 }}>
          DiagnosAI v2.0 is decision support. It suggests a workup and never orders, schedules,
          bills or prescribes. All data on this page is synthetic.
        </p>
        <Button
          variant="secondary"
          className="min-h-[44px] rounded-full px-6"
          onClick={() => navigate("code-lists")}
        >
          View axSpA code lists
        </Button>
      </footer>
    </div>
  );
}
