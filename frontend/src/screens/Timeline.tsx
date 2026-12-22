// @ts-nocheck -- generated from the approved design under its JS runtime contract; not hand-written TypeScript.
/* eslint-disable @typescript-eslint/no-unused-vars */
import React from "react";

import * as UI from "@/lib/ui";
import { Icons } from "@/lib/icons";
import { brand } from "@/lib/brand";
import { useNavigate, useSwitchPersona } from "@/lib/navigate";

const { Button, Input, Label, Switch, Tabs, Empty } = UI;

const { Search, X, ChevronDown, Users, FileText, Package, Clock, ArrowLeft, AlertCircle } = Icons;

const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
const LINE = "color-mix(in srgb, var(--brand-fg) 22%, transparent)";
const TINT = "color-mix(in srgb, var(--brand-fg) 6%, var(--brand-bg))";

const PATIENTS = [
  { id: "marcus", name: "Marcus", synth: "synth-hero-01" },
  { id: "priya", name: "Priya", synth: "synth-hero-02" },
  { id: "hannah", name: "Hannah", synth: "synth-hero-03" },
  { id: "maya", name: "Maya", synth: "synth-hero-04" },
  { id: "luis", name: "Luis", synth: "synth-hero-05" },
  { id: "dana", name: "Dana", synth: "synth-hero-06" },
];

const VIEWERS = [
  ...PATIENTS.map((p) => ({
    id: p.id,
    label: p.name + " (patient, " + p.synth + ")",
    role: "patient",
    name: p.name,
    patientId: p.id,
  })),
  { id: "patel", label: "Dr. Patel (primary care)", role: "clinician", name: "Dr. Patel" },
  { id: "chen", label: "Dr. Chen (rheumatology)", role: "clinician", name: "Dr. Chen" },
];

// [id, date, source (R = Record, C = Insurance claim), description, provider]
const DATA = {
  marcus: [
    [
      "m1",
      "2019-03-12",
      "C",
      "Office visit, lower back pain",
      "Dr. Alan Okafor, Riverside Family Medicine",
    ],
    ["m2", "2020-09-03", "C", "Pharmacy fill: naproxen 500 mg, 30 tablets", "Greenway Pharmacy"],
    ["m3", "2021-06-18", "C", "Physical therapy visit, low back", "Lakeshore Physical Therapy"],
    [
      "m4",
      "2022-02-09",
      "R",
      "Eye clinic visit, red and painful eye",
      "Dr. Lena Sorensen, Clearview Eye Care",
    ],
    ["m5", "2023-03-14", "R", "Lab result: HLA-B27, positive", "Riverside Family Medicine"],
    [
      "m6",
      "2023-03-14",
      "R",
      "Lab result: C-reactive protein, 9 mg/L",
      "Riverside Family Medicine",
    ],
    [
      "m7",
      "2024-05-21",
      "C",
      "Orthopedic visit, back pain with morning stiffness",
      "Dr. Mei Tran, Northgate Orthopedics",
    ],
    [
      "m8",
      "2025-11-04",
      "R",
      "Primary care visit, back pain lasting over 3 months",
      "Dr. Alan Okafor, Riverside Family Medicine",
    ],
  ],
  priya: [
    [
      "p1",
      "2021-04-08",
      "R",
      "Primary care visit, heel pain and fatigue",
      "Dr. Nora Whitfield, Maple Street Clinic",
    ],
    ["p2", "2021-04-08", "R", "Lab result: HLA-B27, negative", "Maple Street Clinic"],
    ["p3", "2022-01-19", "C", "Pharmacy fill: ibuprofen 600 mg, 60 tablets", "Harbor Pharmacy"],
    [
      "p4",
      "2022-10-11",
      "R",
      "Lab result: C-reactive protein, normal range",
      "Maple Street Clinic",
    ],
    [
      "p5",
      "2023-07-26",
      "R",
      "Visit note: problem list updated",
      "Dr. Nora Whitfield, Maple Street Clinic",
    ],
    ["p6", "2024-03-02", "C", "Physical therapy visit, hips and heels", "Bayfront Rehab"],
  ],
  hannah: [
    ["h1", "2024-02-14", "R", "Hospital stay: labor and delivery", "Westbrook Women's Hospital"],
    ["h2", "2024-05-06", "C", "Postpartum check-up", "Dr. Elena Voss, Westbrook Women's Health"],
    [
      "h3",
      "2024-09-17",
      "C",
      "Office visit, buttock and hip pain",
      "Dr. Daniel Reyes, Cedar Family Care",
    ],
    ["h4", "2024-10-02", "R", "Lab result: C-reactive protein, normal range", "Cedar Family Care"],
    ["h5", "2024-10-02", "R", "Lab result: HLA-B27, positive", "Cedar Family Care"],
    [
      "h6",
      "2025-01-23",
      "R",
      "MRI of the pelvis, report on file",
      "Dr. Samira Hadley, Lakeshore Imaging",
    ],
  ],
  maya: [
    [
      "y1",
      "2021-08-10",
      "R",
      "Eye clinic visit, red painful eye, left",
      "Dr. Lena Sorensen, Clearview Eye Care",
    ],
    [
      "y2",
      "2022-11-29",
      "R",
      "Eye clinic visit, red painful eye, right",
      "Dr. Lena Sorensen, Clearview Eye Care",
    ],
    ["y3", "2023-04-05", "C", "Pharmacy fill: prednisolone eye drops", "Greenway Pharmacy"],
    [
      "y4",
      "2024-06-13",
      "R",
      "Primary care visit, morning back stiffness noted",
      "Dr. Alan Okafor, Riverside Family Medicine",
    ],
    ["y5", "2025-09-09", "C", "Primary care visit, annual check-up", null],
  ],
  luis: [
    ["l1", "2026-03-04", "R", "Urgent care visit, lower back pain", "Eastside Urgent Care"],
    ["l2", "2026-03-04", "C", "Claim for urgent care visit", "Eastside Urgent Care"],
    ["l3", "2026-05-19", "C", "Pharmacy fill: meloxicam 15 mg, 30 tablets", "Pine Ridge Pharmacy"],
    [
      "l4",
      "2026-08-27",
      "R",
      "Primary care visit, back pain follow-up",
      "Dr. Grace Lindqvist, Pine Ridge Health",
    ],
    ["l5", "2026-12-02", "C", "Physical therapy visit", null],
  ],
  dana: [
    [
      "d1",
      "2022-02-03",
      "R",
      "Primary care visit, widespread aching and poor sleep",
      "Dr. Hugo Baptiste, Oak Lane Medical",
    ],
    ["d2", "2022-05-17", "C", "Office visit, fatigue", "Oak Lane Medical"],
    ["d3", "2022-09-08", "R", "Lab result: C-reactive protein, normal range", "Oak Lane Medical"],
    ["d4", "2023-01-24", "C", "Pharmacy fill: ibuprofen 400 mg, 60 tablets", "Harbor Pharmacy"],
    ["d5", "2023-08-15", "C", "Sleep medicine visit", "Dr. Tessa Ng, Meridian Sleep Center"],
    ["d6", "2024-04-30", "R", "Lab result: thyroid panel, normal range", "Oak Lane Medical"],
    [
      "d7",
      "2025-06-12",
      "C",
      "Primary care visit, widespread pain",
      "Dr. Hugo Baptiste, Oak Lane Medical",
    ],
  ],
};

// Where a clinician lands when following an evidence link from the case summary.
const EVIDENCE = {
  marcus: { id: "m5", label: "HLA-B27 positive" },
  priya: { id: "p2", label: "HLA-B27 negative" },
  hannah: { id: "h6", label: "MRI of the pelvis" },
  maya: { id: "y2", label: "Second eye clinic visit" },
  luis: { id: "l1", label: "Urgent care visit" },
  dana: { id: "d3", label: "C-reactive protein, normal range" },
};

const PARTIAL = {
  luis: "We could reach about 10 months of history. Older records haven't been connected yet, so earlier care won't appear here.",
};

const fmt = (iso) => {
  const [y, m, d] = iso.split("-");
  return MONTHS[+m - 1] + " " + +d + ", " + y;
};

const selectStyle = {
  minHeight: 44,
  borderRadius: 40,
  border: "1px solid " + LINE,
  background: "var(--brand-bg)",
  color: "var(--brand-fg)",
  fontSize: 15,
  padding: "0 16px",
  width: "100%",
};

function SourceTag({ source }) {
  const isRecord = source === "R";
  return (
    <span
      className="inline-flex items-center gap-2 rounded-full px-3 py-1 whitespace-nowrap"
      style={{
        fontSize: 13,
        fontWeight: 600,
        background: isRecord ? brand.primaryColor : "transparent",
        color: isRecord ? "var(--brand-bg)" : "var(--brand-fg)",
        border: "1px solid " + brand.primaryColor,
      }}
    >
      {isRecord ? (
        <FileText size={12} aria-hidden="true" />
      ) : (
        <Package size={12} aria-hidden="true" />
      )}
      {isRecord ? "Record" : "Insurance claim"}
    </span>
  );
}

export default function Screen() {
  const navigate = useNavigate();
  const switchPersona = useSwitchPersona();
  const [viewerId, setViewerId] = React.useState("marcus");
  const [subject, setSubject] = React.useState("marcus");
  const [highlight, setHighlight] = React.useState(null);
  const [block, setBlock] = React.useState(null);
  const [tab, setTab] = React.useState("all");
  const [query, setQuery] = React.useState("");
  const [newestFirst, setNewestFirst] = React.useState(true);
  const [loading, setLoading] = React.useState(true);
  const hiRef = React.useRef(null);

  const viewer = VIEWERS.find((v) => v.id === viewerId);
  const isClinician = viewer.role === "clinician";
  const person = PATIENTS.find((p) => p.id === subject);
  const refusedOther = !isClinician && subject !== viewer.patientId;

  React.useEffect(() => {
    setLoading(true);
    const t = setTimeout(() => setLoading(false), 400);
    return () => clearTimeout(t);
  }, [subject]);

  React.useEffect(() => {
    if (!loading && highlight && hiRef.current) {
      hiRef.current.scrollIntoView({ block: "center" });
      hiRef.current.focus({ preventScroll: true });
    }
  }, [loading, highlight, subject, tab, query]);

  const all = DATA[subject].map(([id, date, source, desc, provider]) => ({
    id,
    date,
    source,
    desc,
    provider,
  }));
  const nRecord = all.filter((i) => i.source === "R").length;
  const nClaim = all.length - nRecord;

  const q = query.trim().toLowerCase();
  const shown = all
    .filter((i) => tab === "all" || (tab === "record" ? i.source === "R" : i.source === "C"))
    .filter((i) => !q || (i.desc + " " + (i.provider || "")).toLowerCase().includes(q))
    .sort((a, b) => (a.date === b.date ? a.id.localeCompare(b.id) : a.date.localeCompare(b.date)));
  if (newestFirst) shown.reverse();

  const groups = [];
  shown.forEach((i) => {
    const y = i.date.slice(0, 4);
    const last = groups[groups.length - 1];
    if (last && last.year === y) last.items.push(i);
    else groups.push({ year: y, items: [i] });
  });

  const hiHidden = highlight && !shown.some((i) => i.id === highlight);

  const changeViewer = (id) => {
    const v = VIEWERS.find((x) => x.id === id);
    setViewerId(id);
    setBlock(null);
    setTab("all");
    setQuery("");
    if (v.role === "patient") {
      setSubject(v.patientId);
      setHighlight(null);
    } else {
      setHighlight(EVIDENCE[subject].id);
    }
  };
  const changeSubject = (id) => {
    setSubject(id);
    setBlock(null);
    setTab("all");
    setQuery("");
    setHighlight(isClinician ? EVIDENCE[id].id : null);
  };
  const tryClinicianPage = () => {
    if (isClinician) navigate("patients");
    else setBlock("clinician");
  };

  const evidenceItem = highlight ? all.find((i) => i.id === highlight) : null;
  const refused = block === "clinician" || refusedOther;

  return (
    <div
      style={{
        fontFamily: brand.fontBody,
        color: "var(--brand-fg)",
        background: "var(--brand-bg)",
        fontSize: 15,
        lineHeight: 1.5,
      }}
    >
      <style>{`
        .ht-focus:focus-visible, .ht-entry:focus-visible { outline: 2px solid var(--brand-fg); outline-offset: 2px; }
        .ht-btn { transition: background-color 180ms ease, color 180ms ease, border-color 180ms ease; }
        .ht-enter { animation: ht-in 300ms ease both; }
        .ht-skel { animation: ht-pulse 500ms ease-in-out infinite alternate; }
        @keyframes ht-in { from { opacity: 0; transform: translateY(8px); } to { opacity: 1; transform: none; } }
        @keyframes ht-pulse { from { opacity: 0.5; } to { opacity: 1; } }
        @media (prefers-reduced-motion: reduce) { .ht-enter, .ht-skel { animation: none; } .ht-btn, .ht-chev { transition: none !important; } }
      `}</style>

      <div className="mx-auto w-full px-4 py-10 md:px-10" style={{ maxWidth: 1440 }}>
        <div
          role="note"
          className="mb-6 inline-flex items-center gap-2 rounded-full px-4 py-2"
          style={{ border: "1px solid " + brand.primaryColor, fontSize: 13 }}
        >
          <AlertCircle size={14} aria-hidden="true" />
          All data here is synthetic. No real patient data or PHI is held.
        </div>

        <header className="flex flex-wrap items-end justify-between gap-4">
          <div>
            <h1
              style={{
                fontFamily: brand.fontHeading,
                fontSize: 28,
                fontWeight: 600,
                lineHeight: 1.2,
              }}
            >
              {isClinician ? "Health story: " + person.name : "Your health story"}
            </h1>
            <p className="mt-2" style={{ color: "var(--brand-fg-muted)", maxWidth: 640 }}>
              {isClinician
                ? "Records and insurance claims for " +
                  person.name +
                  " (" +
                  person.synth +
                  ") in one list, ordered by date."
                : "Every record and insurance claim we could reach, in one list ordered by date. " +
                  person.name +
                  ", " +
                  person.synth +
                  "."}
            </p>
          </div>
          <div className="flex flex-wrap gap-2">
            {isClinician ? (
              <Button
                className="ht-btn ht-focus rounded-full"
                style={{ minHeight: 44 }}
                onClick={() => navigate("case")}
              >
                <ArrowLeft size={14} aria-hidden="true" /> Back to case summary
              </Button>
            ) : null}
            <Button
              variant="secondary"
              className="ht-btn ht-focus rounded-full"
              style={{ minHeight: 44 }}
              onClick={switchPersona}
            >
              Switch persona
            </Button>
          </div>
        </header>

        <div className="mt-10 grid gap-6 lg:grid-cols-3">
          <main className="lg:col-span-2" aria-labelledby="timeline-h">
            {isClinician && evidenceItem ? (
              <section
                className="ht-enter mb-6 flex flex-wrap items-center justify-between gap-3 p-5"
                aria-label="Evidence link"
                style={{
                  border: "1px solid " + brand.primaryColor,
                  borderRadius: 40,
                  background: TINT,
                  paddingLeft: 24,
                  paddingRight: 24,
                }}
              >
                <p style={{ fontSize: 15 }}>
                  <strong>You followed an evidence link: {EVIDENCE[subject].label}.</strong>
                  <span
                    className="mt-1 flex flex-wrap items-center gap-2"
                    style={{ color: "var(--brand-fg-muted)" }}
                  >
                    <span style={{ fontVariantNumeric: "tabular-nums" }}>
                      {fmt(evidenceItem.date)}
                    </span>
                    <SourceTag source={evidenceItem.source} />
                  </span>
                </p>
                <Button
                  variant="secondary"
                  className="ht-btn ht-focus rounded-full"
                  style={{ minHeight: 44 }}
                  onClick={() => setHighlight(null)}
                >
                  <X size={14} aria-hidden="true" /> Clear highlight
                </Button>
              </section>
            ) : null}

            {refused ? (
              <div
                className="ht-enter p-6"
                style={{ border: "1px solid " + LINE, borderRadius: 40 }}
                role="alert"
              >
                {block === "clinician" ? (
                  <Empty
                    title="That page is for clinicians"
                    description={
                      "You're signed in as " +
                      viewer.name +
                      ", a patient persona. Dr. Patel or Dr. Chen can open the patient list. Switch persona to continue as a clinician."
                    }
                    action={
                      <Button
                        className="ht-btn ht-focus rounded-full"
                        style={{ minHeight: 44 }}
                        onClick={switchPersona}
                      >
                        Switch persona
                      </Button>
                    }
                  />
                ) : (
                  <Empty
                    title="This timeline belongs to someone else"
                    description={
                      "You're signed in as " +
                      viewer.name +
                      ". A patient persona opens only its own records. Clinician personas can open any of the six synthetic patients."
                    }
                    action={
                      <Button
                        className="ht-btn ht-focus rounded-full"
                        style={{ minHeight: 44 }}
                        onClick={() => changeSubject(viewer.patientId)}
                      >
                        Back to your timeline
                      </Button>
                    }
                  />
                )}
              </div>
            ) : (
              <>
                <div className="flex flex-wrap items-center justify-between gap-3">
                  <h2 id="timeline-h" style={{ fontSize: 24, fontWeight: 600, lineHeight: 1.2 }}>
                    Timeline
                  </h2>
                  <Button
                    variant="secondary"
                    className="ht-btn ht-focus rounded-full"
                    style={{ minHeight: 44 }}
                    onClick={() => setNewestFirst(!newestFirst)}
                    aria-label={
                      newestFirst
                        ? "Ordered newest first. Switch to oldest first"
                        : "Ordered oldest first. Switch to newest first"
                    }
                  >
                    {newestFirst ? "Newest first" : "Oldest first"}
                    <ChevronDown
                      size={14}
                      aria-hidden="true"
                      className="ht-chev"
                      style={{
                        transform: newestFirst ? "none" : "rotate(180deg)",
                        transition: "transform 180ms ease",
                      }}
                    />
                  </Button>
                </div>

                <div className="mt-4 grid gap-3 md:grid-cols-2 md:items-center">
                  <div className="overflow-x-auto">
                    <Tabs
                      tabs={[
                        { key: "all", label: "All " + all.length },
                        { key: "record", label: "Record " + nRecord },
                        { key: "claim", label: "Insurance claim " + nClaim },
                      ]}
                      active={tab}
                      onChange={setTab}
                    />
                  </div>
                  <div>
                    <Label htmlFor="ht-search" className="sr-only">
                      Search the timeline
                    </Label>
                    <div className="relative">
                      <Search
                        size={14}
                        aria-hidden="true"
                        className="pointer-events-none absolute"
                        style={{ left: 16, top: 15, color: "var(--brand-fg-muted)" }}
                      />
                      <Input
                        id="ht-search"
                        value={query}
                        onChange={(e) => setQuery(e.target.value)}
                        placeholder="Search by description or provider"
                        className="ht-focus"
                        style={{ borderRadius: 40, minHeight: 44, paddingLeft: 40, fontSize: 15 }}
                      />
                    </div>
                  </div>
                </div>

                <p
                  className="mt-3"
                  style={{
                    fontSize: 13,
                    color: "var(--brand-fg-muted)",
                    fontVariantNumeric: "tabular-nums",
                  }}
                  aria-live="polite"
                >
                  Showing {shown.length} of {all.length} entries,{" "}
                  {newestFirst ? "newest" : "oldest"} first.
                </p>

                {PARTIAL[subject] && !loading ? (
                  <div
                    className="mt-4 flex items-start gap-3 p-5"
                    style={{
                      border: "1px solid " + LINE,
                      borderRadius: 40,
                      paddingLeft: 24,
                      paddingRight: 24,
                      fontSize: 13,
                    }}
                    role="status"
                  >
                    <Clock size={16} aria-hidden="true" className="mt-1 shrink-0" />
                    <span>{PARTIAL[subject]}</span>
                  </div>
                ) : null}

                {hiHidden && !loading ? (
                  <div
                    className="mt-4 flex flex-wrap items-center justify-between gap-3 p-5"
                    style={{
                      border: "1px solid " + LINE,
                      borderRadius: 40,
                      paddingLeft: 24,
                      paddingRight: 24,
                      fontSize: 13,
                    }}
                    role="status"
                  >
                    <span>
                      The entry from the evidence link is hidden by your filter or search.
                    </span>
                    <Button
                      variant="secondary"
                      className="ht-btn ht-focus rounded-full"
                      style={{ minHeight: 44 }}
                      onClick={() => {
                        setTab("all");
                        setQuery("");
                      }}
                    >
                      Show all entries
                    </Button>
                  </div>
                ) : null}

                {loading ? (
                  <ol
                    className="mt-6 space-y-4"
                    aria-busy="true"
                    aria-label="Loading your timeline"
                  >
                    {[0, 1, 2].map((n) => (
                      <li
                        key={n}
                        className="ht-skel p-6"
                        style={{ border: "1px solid " + LINE, borderRadius: 40, height: 112 }}
                      >
                        <div
                          style={{ height: 12, width: 96, borderRadius: 40, background: TINT }}
                        />
                        <div
                          className="mt-3"
                          style={{ height: 16, width: "70%", borderRadius: 40, background: TINT }}
                        />
                        <div
                          className="mt-2"
                          style={{ height: 12, width: "40%", borderRadius: 40, background: TINT }}
                        />
                      </li>
                    ))}
                  </ol>
                ) : shown.length === 0 ? (
                  <div
                    className="mt-6 p-6"
                    style={{ border: "1px solid " + LINE, borderRadius: 40 }}
                  >
                    <Empty
                      title="Nothing matches that search"
                      description="No entry has those words in its description or provider. Clear the search or show every source to see the whole list."
                      action={
                        <Button
                          variant="secondary"
                          className="ht-btn ht-focus rounded-full"
                          style={{ minHeight: 44 }}
                          onClick={() => {
                            setTab("all");
                            setQuery("");
                          }}
                        >
                          Clear search and filter
                        </Button>
                      }
                    />
                  </div>
                ) : (
                  <div key={subject + String(newestFirst)} className="ht-enter mt-6 space-y-6">
                    {groups.map((g) => (
                      <section key={g.year} aria-label={"Entries from " + g.year}>
                        <h3
                          style={{
                            fontSize: 15,
                            fontWeight: 600,
                            fontVariantNumeric: "tabular-nums",
                            color: "var(--brand-fg-muted)",
                          }}
                        >
                          {g.year}
                        </h3>
                        <ol className="mt-3 space-y-3">
                          {g.items.map((i) => {
                            const isHi = isClinician && i.id === highlight;
                            return (
                              <li key={i.id}>
                                <article
                                  ref={isHi ? hiRef : null}
                                  tabIndex={isHi ? -1 : undefined}
                                  id={"entry-" + i.id}
                                  className="ht-entry p-6"
                                  aria-label={isHi ? "Linked entry: " + i.desc : undefined}
                                  style={{
                                    border: "1px solid " + (isHi ? brand.primaryColor : LINE),
                                    outline: isHi ? "2px solid " + brand.primaryColor : undefined,
                                    outlineOffset: isHi ? 2 : undefined,
                                    borderRadius: 40,
                                    background: isHi ? TINT : "transparent",
                                    paddingLeft: 24,
                                    paddingRight: 24,
                                  }}
                                >
                                  <div className="flex flex-wrap items-center justify-between gap-2">
                                    <time
                                      dateTime={i.date}
                                      style={{
                                        fontSize: 13,
                                        fontWeight: 600,
                                        fontVariantNumeric: "tabular-nums",
                                      }}
                                    >
                                      {fmt(i.date)}
                                    </time>
                                    <span className="flex flex-wrap items-center gap-2">
                                      {isHi ? (
                                        <span
                                          className="rounded-full px-3 py-1"
                                          style={{
                                            fontSize: 13,
                                            background: TINT,
                                            border: "1px solid " + LINE,
                                          }}
                                        >
                                          Evidence link lands here
                                        </span>
                                      ) : null}
                                      <SourceTag source={i.source} />
                                    </span>
                                  </div>
                                  <p className="mt-2" style={{ fontSize: 15, fontWeight: 500 }}>
                                    {i.desc}
                                  </p>
                                  <p
                                    className="mt-1"
                                    style={{ fontSize: 13, color: "var(--brand-fg-muted)" }}
                                  >
                                    {i.provider
                                      ? "Provider: " + i.provider
                                      : "Provider not listed on this entry"}
                                  </p>
                                </article>
                              </li>
                            );
                          })}
                        </ol>
                      </section>
                    ))}
                  </div>
                )}
              </>
            )}
          </main>

          <aside className="space-y-6" aria-label="About this timeline">
            <section
              className="p-6"
              style={{
                border: "1px solid " + LINE,
                borderRadius: 40,
                paddingLeft: 24,
                paddingRight: 24,
              }}
            >
              <h2 style={{ fontSize: 24, fontWeight: 600, lineHeight: 1.2 }}>
                Where entries come from
              </h2>
              <dl className="mt-4 space-y-4">
                <div>
                  <dt>
                    <SourceTag source="R" />
                  </dt>
                  <dd
                    className="mt-2"
                    style={{
                      fontSize: 13,
                      color: "var(--brand-fg-muted)",
                      fontVariantNumeric: "tabular-nums",
                    }}
                  >
                    <strong style={{ color: "var(--brand-fg)" }}>
                      {refused ? "-" : nRecord} entries.
                    </strong>{" "}
                    Taken from your care team's electronic health record.
                  </dd>
                </div>
                <div>
                  <dt>
                    <SourceTag source="C" />
                  </dt>
                  <dd
                    className="mt-2"
                    style={{
                      fontSize: 13,
                      color: "var(--brand-fg-muted)",
                      fontVariantNumeric: "tabular-nums",
                    }}
                  >
                    <strong style={{ color: "var(--brand-fg)" }}>
                      {refused ? "-" : nClaim} entries.
                    </strong>{" "}
                    Taken from claims your insurer received. A visit can show up as both, and each
                    keeps its own tag.
                  </dd>
                </div>
              </dl>
              <p className="mt-4" style={{ fontSize: 13, color: "var(--brand-fg-muted)" }}>
                Care you paid for yourself, such as cash-pay visits, won't appear in claims. If
                something is missing, tell your clinician.
              </p>
            </section>

            <section
              className="p-6"
              style={{
                border: "1px solid " + LINE,
                borderRadius: 40,
                paddingLeft: 24,
                paddingRight: 24,
              }}
            >
              <h2 style={{ fontSize: 24, fontWeight: 600, lineHeight: 1.2 }}>Demo session</h2>
              <p className="mt-2" style={{ fontSize: 13, color: "var(--brand-fg-muted)" }}>
                Stands in for sign-in. No password is asked for or stored.
              </p>
              <div className="mt-4 space-y-4">
                <div>
                  <Label htmlFor="ht-viewer">Viewing as</Label>
                  <select
                    id="ht-viewer"
                    className="ht-focus mt-1"
                    style={selectStyle}
                    value={viewerId}
                    onChange={(e) => changeViewer(e.target.value)}
                  >
                    <optgroup label="Patients">
                      {VIEWERS.filter((v) => v.role === "patient").map((v) => (
                        <option key={v.id} value={v.id}>
                          {v.label}
                        </option>
                      ))}
                    </optgroup>
                    <optgroup label="Clinicians">
                      {VIEWERS.filter((v) => v.role === "clinician").map((v) => (
                        <option key={v.id} value={v.id}>
                          {v.label}
                        </option>
                      ))}
                    </optgroup>
                  </select>
                </div>
                <div>
                  <Label htmlFor="ht-subject">Open the timeline of</Label>
                  <select
                    id="ht-subject"
                    className="ht-focus mt-1"
                    style={selectStyle}
                    value={subject}
                    onChange={(e) => changeSubject(e.target.value)}
                  >
                    {PATIENTS.map((p) => (
                      <option key={p.id} value={p.id}>
                        {p.name} ({p.synth})
                      </option>
                    ))}
                  </select>
                </div>
                <Button
                  variant="secondary"
                  className="ht-btn ht-focus rounded-full"
                  style={{ minHeight: 44 }}
                  onClick={tryClinicianPage}
                >
                  <Users size={14} aria-hidden="true" /> Open the patient list
                </Button>
              </div>
            </section>
          </aside>
        </div>

        <footer
          className="mt-10 flex flex-wrap items-center justify-between gap-3 pt-6"
          style={{ borderTop: "1px solid " + LINE, fontSize: 13, color: "var(--brand-fg-muted)" }}
        >
          <span>
            DiagnosAI v2.0. Synthetic data only. This page organizes records and does not interpret
            them.
          </span>
          <button
            className="ht-btn ht-focus rounded-full px-4 underline"
            style={{ minHeight: 44 }}
            onClick={() => navigate("code-lists")}
          >
            View axSpA code lists
          </button>
        </footer>
      </div>
    </div>
  );
}
