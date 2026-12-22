// @ts-nocheck -- generated from the approved design under its JS runtime contract; not hand-written TypeScript.
/* eslint-disable @typescript-eslint/no-unused-vars */
import React from "react";

import * as UI from "@/lib/ui";
import { Icons } from "@/lib/icons";
import { brand } from "@/lib/brand";
import { useNavigate, useSwitchPersona } from "@/lib/navigate";

const { Switch, Avatar, Separator } = UI;

const { Search, Filter } = Icons;

const PATIENTS = [
  {
    id: "synth-hero-01",
    name: "Marcus",
    age: 31,
    tier: "High",
    months: 84,
    providers: 4,
    reason:
      "Back pain since age 22 with an inflammatory pattern, HLA-B27 positive and uveitis, seen by four providers. Consider axSpA.",
  },
  {
    id: "synth-hero-04",
    name: "Maya",
    age: 29,
    tier: "High",
    months: 66,
    providers: 3,
    reason:
      "Two uveitis episodes and patient-reported back stiffness. Her cash-pay chiropractic care is not in claims.",
  },
  {
    id: "synth-hero-02",
    name: "Priya",
    age: 38,
    tier: "Moderate",
    months: 72,
    providers: 5,
    reason:
      "Stiffness, NSAID response and family psoriasis. Negative HLA-B27 and normal CRP do not rule out axSpA. Labeled fibromyalgia and anxiety.",
  },
  {
    id: "synth-hero-03",
    name: "Hannah",
    age: 34,
    tier: "Moderate",
    months: 60,
    providers: 3,
    reason:
      "ASAS-style rules fire, but onset after delivery, iliac-side-only sclerosis and no erosions fit osteitis condensans ilii.",
  },
  {
    id: "synth-hero-06",
    name: "Dana",
    age: 45,
    tier: "Moderate",
    months: 48,
    providers: 7,
    reason:
      "Widespread pain, poor sleep and many visits. Normal labs and poor NSAID response count against axSpA.",
  },
  {
    id: "synth-hero-05",
    name: "Luis",
    age: 42,
    tier: "Insufficient history",
    months: 10,
    providers: 1,
    reason:
      "Only about 10 months of records are reachable. Patient intake and older records are needed before a tier means anything.",
  },
];

const FILTERS = ["All", "High", "Moderate", "Low", "Insufficient history"];
const ORDER = { High: 0, Moderate: 1, Low: 2, "Insufficient history": 3 };
const LEVEL = { High: 3, Moderate: 2, Low: 1, "Insufficient history": 0 };
const MAX_MONTHS = 96;

const TIER_HELP = [
  ["High", "Strong signals line up. Open the case and check the evidence."],
  ["Moderate", "Some signals, some against. Read the counter-evidence first."],
  ["Low", "Enough history was reachable and few signals were found."],
  [
    "Insufficient history",
    "Too little history to judge. This is not reassurance, and it is never shown as Low.",
  ],
];

function TierChip({ tier }) {
  const insufficient = tier === "Insufficient history";
  const high = tier === "High";
  const level = LEVEL[tier];
  return (
    <span
      data-tier={tier}
      className="inline-flex items-center gap-2 rounded-full whitespace-nowrap"
      style={{
        padding: "8px 12px",
        fontSize: 13,
        fontWeight: 600,
        backgroundColor: high ? brand.primaryColor : "transparent",
        color: high ? "var(--brand-bg)" : "var(--brand-fg)",
        border: insufficient ? "1px dashed var(--brand-fg)" : "1px solid var(--brand-fg)",
      }}
    >
      {insufficient ? (
        <Icons.Clock size={14} aria-hidden="true" />
      ) : (
        <span className="inline-flex gap-1" aria-hidden="true">
          {[1, 2, 3].map((n) => (
            <span
              key={n}
              style={{
                width: 8,
                height: 8,
                borderRadius: 8,
                border: "1px solid currentColor",
                backgroundColor: n <= level ? "currentColor" : "transparent",
              }}
            />
          ))}
        </span>
      )}
      {tier}
    </span>
  );
}

export default function Screen() {
  const navigate = useNavigate();
  const switchPersona = useSwitchPersona();
  const [query, setQuery] = React.useState("");
  const [filter, setFilter] = React.useState("All");
  const [sort, setSort] = React.useState("attention");

  const counts = FILTERS.reduce((acc, f) => {
    acc[f] = f === "All" ? PATIENTS.length : PATIENTS.filter((p) => p.tier === f).length;
    return acc;
  }, {});

  const q = query.trim().toLowerCase();
  const rows = PATIENTS.filter(
    (p) =>
      (filter === "All" || p.tier === filter) &&
      (!q || (p.name + " " + p.id + " " + p.reason).toLowerCase().includes(q)),
  ).sort((a, b) =>
    sort === "months" ? b.months - a.months : ORDER[a.tier] - ORDER[b.tier] || b.months - a.months,
  );

  const clear = () => {
    setQuery("");
    setFilter("All");
  };

  const hairline = "1px solid var(--brand-fg-muted)";
  const fieldStyle = {
    border: hairline,
    borderRadius: 40,
    padding: "12px 20px",
    fontSize: 15,
    backgroundColor: "var(--brand-bg)",
    color: "var(--brand-fg)",
    minHeight: 44,
  };

  return (
    <div
      style={{
        fontFamily: brand.fontBody,
        color: "var(--brand-fg)",
        backgroundColor: "var(--brand-bg)",
        minHeight: "100%",
      }}
    >
      <style>{`
        .dx-focus:focus-visible { outline: 2px solid var(--brand-fg); outline-offset: 2px; }
        .dx-btn { transition: background-color 180ms, color 180ms, border-color 180ms; }
        .dx-btn:hover:not(:disabled) { background-color: var(--brand-fg); color: var(--brand-bg); }
        .dx-btn:active:not(:disabled) { opacity: .85; }
        .dx-row { transition: border-color 180ms; animation: dx-in 300ms ease-out both; }
        .dx-row:hover { border-color: var(--brand-fg); }
        .dx-bar { transition: width 500ms; }
        @keyframes dx-in { from { opacity: 0; transform: translateY(8px); } to { opacity: 1; transform: none; } }
        @media (prefers-reduced-motion: reduce) { .dx-row { animation: none; } .dx-btn, .dx-row, .dx-bar { transition: none; } }
      `}</style>

      <div className="mx-auto w-full" style={{ maxWidth: 1440, padding: "24px 16px 40px" }}>
        <div
          className="flex flex-wrap items-center justify-between gap-3"
          style={{ marginBottom: 40 }}
        >
          <p
            className="inline-flex items-center gap-2 rounded-full"
            style={{
              border: "1px dashed var(--brand-fg-muted)",
              padding: "8px 16px",
              fontSize: 13,
            }}
          >
            <Icons.AlertCircle size={14} aria-hidden="true" />
            All data in DiagnosAI v2.0 is synthetic. No real patient information.
          </p>
          <p
            className="flex flex-wrap items-center gap-2"
            style={{ fontSize: 13, color: "var(--brand-fg-muted)" }}
          >
            <Icons.User size={14} aria-hidden="true" />
            Viewing as Dr. Patel, PCP (demo persona)
            <button
              type="button"
              className="dx-btn dx-focus rounded-full"
              onClick={switchPersona}
              style={{
                border: hairline,
                padding: "8px 16px",
                fontSize: 13,
                minHeight: 44,
                color: "var(--brand-fg)",
                backgroundColor: "transparent",
              }}
            >
              Switch persona
            </button>
          </p>
        </div>

        <div className="grid gap-10 lg:grid-cols-3">
          <section className="lg:col-span-2" aria-labelledby="patients-h">
            <h1
              id="patients-h"
              style={{
                fontSize: 28,
                fontWeight: 600,
                lineHeight: 1.2,
                fontFamily: brand.fontHeading,
              }}
            >
              Patients to review
            </h1>
            <p
              style={{
                fontSize: 15,
                lineHeight: 1.5,
                color: "var(--brand-fg-muted)",
                marginTop: 8,
                maxWidth: 640,
              }}
            >
              Six synthetic patients, checked against ASAS and SPARTAN criteria. A tier says
              consider axSpA and here is why. It is not a diagnosis.
            </p>

            <div className="flex flex-wrap items-end gap-4" style={{ marginTop: 24 }}>
              <div className="flex flex-col gap-2 grow" style={{ minWidth: 220 }}>
                <label htmlFor="pt-search" style={{ fontSize: 13, fontWeight: 600 }}>
                  Search patients
                </label>
                <input
                  id="pt-search"
                  type="search"
                  className="dx-focus"
                  value={query}
                  onChange={(e) => setQuery(e.target.value)}
                  placeholder="Name, synth-hero id or reason"
                  style={fieldStyle}
                />
              </div>
              <div className="flex flex-col gap-2">
                <label htmlFor="pt-sort" style={{ fontSize: 13, fontWeight: 600 }}>
                  Sort by
                </label>
                <select
                  id="pt-sort"
                  className="dx-focus"
                  value={sort}
                  onChange={(e) => setSort(e.target.value)}
                  style={fieldStyle}
                >
                  <option value="attention">Needs attention first</option>
                  <option value="months">Most history first</option>
                </select>
              </div>
            </div>

            <div
              role="group"
              aria-label="Filter by tier"
              className="flex flex-wrap gap-2"
              style={{ marginTop: 16 }}
            >
              {FILTERS.map((f) => {
                const on = filter === f;
                return (
                  <button
                    key={f}
                    type="button"
                    aria-pressed={on}
                    onClick={() => setFilter(f)}
                    className="dx-btn dx-focus rounded-full inline-flex items-center gap-2"
                    style={{
                      border: hairline,
                      padding: "8px 16px",
                      fontSize: 13,
                      fontWeight: 600,
                      minHeight: 44,
                      backgroundColor: on ? brand.primaryColor : "transparent",
                      color: on ? "var(--brand-bg)" : "var(--brand-fg)",
                      borderColor: on ? brand.primaryColor : undefined,
                    }}
                  >
                    {on ? <Icons.Check size={14} aria-hidden="true" /> : null}
                    {f}
                    <span style={{ fontVariantNumeric: "tabular-nums", opacity: 0.8 }}>
                      {counts[f]}
                    </span>
                  </button>
                );
              })}
            </div>

            <p
              aria-live="polite"
              style={{
                fontSize: 13,
                color: "var(--brand-fg-muted)",
                marginTop: 16,
                fontVariantNumeric: "tabular-nums",
              }}
            >
              Showing {rows.length} of {PATIENTS.length} patients. Rules last run 21 Dec 2026,
              08:40.
            </p>

            {rows.length === 0 ? (
              <div
                className="dx-row text-center"
                style={{
                  border: "1px dashed var(--brand-fg-muted)",
                  borderRadius: 40,
                  padding: 40,
                  marginTop: 16,
                }}
              >
                <h2 style={{ fontSize: 24, fontWeight: 600 }}>
                  {filter === "Low" && !q ? "No patient is in the Low tier" : "No patients match"}
                </h2>
                <p
                  style={{
                    fontSize: 15,
                    color: "var(--brand-fg-muted)",
                    margin: "8px auto 24px",
                    maxWidth: 440,
                    lineHeight: 1.5,
                  }}
                >
                  {filter === "Low" && !q
                    ? "Low appears only when enough history is reachable and few signals are found. Patients with thin records sit under Insufficient history."
                    : "Nothing fits that search and tier together. Try a name or a synth-hero id, or show every tier."}
                </p>
                <button
                  type="button"
                  onClick={clear}
                  className="dx-btn dx-focus rounded-full"
                  style={{
                    border: "1px solid " + brand.primaryColor,
                    backgroundColor: brand.primaryColor,
                    color: "var(--brand-bg)",
                    padding: "12px 24px",
                    fontSize: 15,
                    fontWeight: 600,
                    minHeight: 44,
                  }}
                >
                  Show all patients
                </button>
              </div>
            ) : (
              <ul
                className="flex flex-col gap-4"
                style={{ marginTop: 16, listStyle: "none", padding: 0 }}
              >
                {rows.map((p) => {
                  const insufficient = p.tier === "Insufficient history";
                  return (
                    <li
                      key={p.id}
                      className="dx-row"
                      style={{
                        border: insufficient ? "1px dashed var(--brand-fg)" : hairline,
                        borderRadius: 40,
                        padding: 24,
                      }}
                    >
                      <div className="grid gap-4 md:grid-cols-3 md:items-start">
                        <div className="flex items-center gap-3 md:col-span-2">
                          <Avatar name={p.name} />
                          <div className="min-w-0">
                            <h2 style={{ fontSize: 24, fontWeight: 600, lineHeight: 1.2 }}>
                              {p.name}
                            </h2>
                            <p
                              style={{
                                fontSize: 13,
                                color: "var(--brand-fg-muted)",
                                fontVariantNumeric: "tabular-nums",
                              }}
                            >
                              {p.id}, age {p.age}
                            </p>
                          </div>
                        </div>
                        <div className="md:justify-self-end">
                          <TierChip tier={p.tier} />
                        </div>
                      </div>

                      <p style={{ fontSize: 15, lineHeight: 1.5, marginTop: 16, maxWidth: 680 }}>
                        {p.reason}
                      </p>

                      <div
                        className="flex flex-wrap items-end justify-between gap-4"
                        style={{ marginTop: 20 }}
                      >
                        <div style={{ minWidth: 200, flexGrow: 1, maxWidth: 360 }}>
                          <p
                            className="flex justify-between gap-2"
                            style={{ fontSize: 13, fontVariantNumeric: "tabular-nums" }}
                          >
                            <span style={{ color: "var(--brand-fg-muted)" }}>
                              History reachable
                            </span>
                            <span style={{ fontWeight: 600 }}>{p.months} months</span>
                          </p>
                          <div
                            role="img"
                            aria-label={p.months + " months of history reachable"}
                            style={{
                              height: 8,
                              borderRadius: 8,
                              border: "1px solid var(--brand-fg-muted)",
                              marginTop: 8,
                              overflow: "hidden",
                            }}
                          >
                            <div
                              className="dx-bar"
                              style={{
                                height: "100%",
                                width: Math.round((p.months / MAX_MONTHS) * 100) + "%",
                                backgroundColor: brand.primaryColor,
                              }}
                            />
                          </div>
                        </div>
                        <button
                          type="button"
                          onClick={() => navigate("case")}
                          aria-label={"Open case for " + p.name}
                          className="dx-btn dx-focus rounded-full inline-flex items-center gap-2"
                          style={{
                            border: "1px solid " + brand.primaryColor,
                            backgroundColor: insufficient ? "transparent" : brand.primaryColor,
                            color: insufficient ? "var(--brand-fg)" : "var(--brand-bg)",
                            padding: "12px 24px",
                            fontSize: 15,
                            fontWeight: 600,
                            minHeight: 44,
                          }}
                        >
                          Open case
                          <Icons.ArrowRight size={16} aria-hidden="true" />
                        </button>
                      </div>
                    </li>
                  );
                })}
              </ul>
            )}
          </section>

          <aside aria-labelledby="read-h" className="lg:col-span-1">
            <div style={{ border: hairline, borderRadius: 40, padding: 24 }}>
              <h2 id="read-h" style={{ fontSize: 24, fontWeight: 600 }}>
                How to read a tier
              </h2>
              <p
                style={{
                  fontSize: 15,
                  color: "var(--brand-fg-muted)",
                  marginTop: 8,
                  lineHeight: 1.5,
                }}
              >
                Tiers come from a rules baseline. Every tier sits next to the reasons behind it.
              </p>
              <dl className="flex flex-col gap-4" style={{ marginTop: 24 }}>
                {TIER_HELP.map(([t, d]) => (
                  <div key={t} className="flex flex-col gap-2">
                    <dt>
                      <TierChip tier={t} />
                    </dt>
                    <dd style={{ fontSize: 13, lineHeight: 1.5, color: "var(--brand-fg-muted)" }}>
                      {d}
                    </dd>
                  </div>
                ))}
              </dl>
              <Separator className="my-6" />
              <p style={{ fontSize: 13, lineHeight: 1.5, color: "var(--brand-fg-muted)" }}>
                This list suggests where to look. It does not order tests, schedule visits or bill.
                ICD-10 and LOINC codes behind the rules are starting points pending clinical review.
              </p>
              <button
                type="button"
                onClick={() => navigate("code-lists")}
                className="dx-btn dx-focus rounded-full inline-flex items-center gap-2"
                style={{
                  border: hairline,
                  padding: "12px 24px",
                  fontSize: 15,
                  fontWeight: 600,
                  minHeight: 44,
                  marginTop: 16,
                  backgroundColor: "transparent",
                  color: "var(--brand-fg)",
                }}
              >
                <Icons.FileText size={16} aria-hidden="true" />
                View axSpA code lists
              </button>
            </div>
          </aside>
        </div>
      </div>
    </div>
  );
}
