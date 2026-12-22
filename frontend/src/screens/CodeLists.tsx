// @ts-nocheck -- generated from the approved design under its JS runtime contract; not hand-written TypeScript.

import React from "react";

import * as UI from "@/lib/ui";
import { Icons } from "@/lib/icons";
import { brand } from "@/lib/brand";
import { useNavigate } from "@/lib/navigate";

const { Input, Label, Table, THead, TBody, TR, TH, TD, Tabs, Empty } = UI;

const LISTS = [
  {
    id: "back",
    system: "ICD-10",
    name: "Back pain and spine",
    family: "M54.5x, M45.x, M46.1x",
    feeds: "ASAS referral criterion: chronic back pain of 3+ months before age 45",
    edited: "2026-12-14",
    codes: [
      { code: "M54.50", desc: "Low back pain, unspecified", used: "Chronic back pain" },
      { code: "M54.51", desc: "Vertebrogenic low back pain", used: "Chronic back pain" },
      { code: "M54.59", desc: "Other low back pain", used: "Chronic back pain" },
      {
        code: "M45.9",
        desc: "Ankylosing spondylitis of unspecified sites",
        used: "Prior axSpA label",
      },
      { code: "M46.1", desc: "Sacroiliitis, not elsewhere classified", used: "Sacroiliitis flag" },
    ],
  },
  {
    id: "eye",
    system: "ICD-10",
    name: "Eye inflammation",
    family: "H20.0x",
    feeds: "SPARTAN points and top evidence: uveitis episodes",
    edited: "2026-12-14",
    codes: [
      {
        code: "H20.00",
        desc: "Unspecified acute and subacute iridocyclitis",
        used: "Uveitis episode",
      },
      { code: "H20.01", desc: "Primary iridocyclitis", used: "Uveitis episode" },
      { code: "H20.02", desc: "Recurrent acute iridocyclitis", used: "Recurrent uveitis" },
    ],
  },
  {
    id: "assoc",
    system: "ICD-10",
    name: "Associated conditions",
    family: "L40.x, K50.x, K51.x",
    feeds: "SPARTAN points: psoriasis and inflammatory bowel disease",
    edited: "2026-12-09",
    codes: [
      { code: "L40.0", desc: "Psoriasis vulgaris", used: "Psoriasis" },
      { code: "L40.50", desc: "Arthropathic psoriasis, unspecified", used: "Psoriasis" },
      {
        code: "K50.90",
        desc: "Crohn's disease, unspecified, without complications",
        used: "Inflammatory bowel disease",
      },
      {
        code: "K51.90",
        desc: "Ulcerative colitis, unspecified, without complications",
        used: "Inflammatory bowel disease",
      },
    ],
  },
  {
    id: "lookalike",
    system: "ICD-10",
    name: "Labels that may not fit",
    family: "M79.7, F41.9, M85.3",
    feeds: "Conflicting labels and look-alike counter-evidence",
    edited: "2026-12-09",
    codes: [
      { code: "M79.7", desc: "Fibromyalgia", used: "Conflicting label" },
      { code: "F41.9", desc: "Anxiety disorder, unspecified", used: "Conflicting label" },
      { code: "M85.3", desc: "Osteitis condensans", used: "Look-alike pattern" },
    ],
  },
  {
    id: "labs",
    system: "LOINC",
    name: "Lab tests",
    family: "1988-5, 4537-7, 26036-4",
    feeds: "Evidence for and against: inflammation markers and HLA-B27",
    edited: "2026-12-02",
    codes: [
      {
        code: "1988-5",
        desc: "C reactive protein [Mass/volume] in Serum or Plasma",
        used: "CRP result",
      },
      {
        code: "4537-7",
        desc: "Erythrocyte sedimentation rate by Westergren method",
        used: "ESR result",
      },
      {
        code: "26036-4",
        desc: "HLA-B27 antigen. Test name to be matched in review",
        used: "HLA-B27 result",
      },
    ],
  },
];

const TABS = [
  { key: "all", label: "All lists" },
  { key: "ICD-10", label: "ICD-10" },
  { key: "LOINC", label: "LOINC" },
];

export default function Screen() {
  const navigate = useNavigate();
  const [tab, setTab] = React.useState("all");
  const [query, setQuery] = React.useState("");
  const [loading, setLoading] = React.useState(false);
  const [copied, setCopied] = React.useState(null);

  const timer = React.useRef(null);
  React.useEffect(() => () => clearTimeout(timer.current), []);

  const hairline = "color-mix(in srgb, var(--brand-fg) 18%, transparent)";
  const q = query.trim().toLowerCase();

  const visible = LISTS.filter((l) => tab === "all" || l.system === tab)
    .map((l) => ({
      ...l,
      codes: l.codes.filter(
        (c) =>
          !q || (c.code + " " + c.desc + " " + c.used + " " + l.name).toLowerCase().includes(q),
      ),
    }))
    .filter((l) => l.codes.length > 0);

  const total = visible.reduce((n, l) => n + l.codes.length, 0);
  const allCodes = LISTS.reduce((n, l) => n + l.codes.length, 0);

  const reload = () => {
    setLoading(true);
    clearTimeout(timer.current);
    timer.current = setTimeout(() => setLoading(false), 900);
  };

  const copyList = (l) => {
    const text = l.codes.map((c) => c.code).join(", ");
    try {
      if (navigator.clipboard) navigator.clipboard.writeText(text);
    } catch {
      // Clipboard unavailable: the copied note still shows.
    }
    setCopied(l.id);
    clearTimeout(timer.current);
    timer.current = setTimeout(() => setCopied(null), 1800);
  };

  const pill = {
    border: "1px solid " + hairline,
    borderRadius: 9999,
    fontSize: 13,
    padding: "8px 12px",
    color: "var(--brand-fg)",
  };

  return (
    <div
      className="mx-auto w-full"
      style={{
        maxWidth: 1440,
        fontFamily: brand.fontBody,
        color: "var(--brand-fg)",
        fontSize: 15,
        lineHeight: 1.5,
      }}
    >
      <style>{`
        .cl-focus:focus-visible, .cl-focus input:focus-visible { outline: 2px solid var(--brand-fg); outline-offset: 2px; }
        .cl-btn { transition: opacity 180ms, transform 180ms; }
        .cl-btn:hover { opacity: .8; }
        .cl-btn:active { transform: scale(.98); }
        .cl-btn:disabled { opacity: .5; cursor: not-allowed; }
        @keyframes cl-in { from { opacity: 0; transform: translateY(8px);} to { opacity: 1; transform: none; } }
        @keyframes cl-pulse { 0%,100% { opacity: .35 } 50% { opacity: .7 } }
        .cl-in { animation: cl-in 300ms ease-out both; }
        .cl-skel { animation: cl-pulse 500ms ease-in-out infinite alternate; }
        @media (prefers-reduced-motion: reduce) {
          .cl-in, .cl-skel { animation: none; }
          .cl-btn { transition: none; }
        }
      `}</style>

      <div className="grid grid-cols-1 gap-6 p-6 lg:grid-cols-3 lg:gap-10 lg:p-10">
        {/* Left column: heading, status, filters */}
        <section className="lg:col-span-1" aria-labelledby="cl-title">
          <div className="flex flex-col gap-6 lg:sticky lg:top-6">
            <div className="flex flex-col gap-3">
              <p style={{ fontSize: 13, color: "var(--brand-fg-muted)" }}>
                {brand.productName || "DiagnosAI v2.0"} · axSpA condition pack
              </p>
              <h1 id="cl-title" style={{ fontSize: 28, fontWeight: 700, lineHeight: 1.2 }}>
                axSpA code lists
              </h1>
              <p style={{ color: "var(--brand-fg-muted)" }}>
                The ICD-10 and LOINC codes the rules read to find back pain, eye inflammation,
                associated conditions and lab results. Every list is a starting point and has not
                been reviewed yet.
              </p>
            </div>

            <div
              className="flex flex-col gap-3 p-5"
              style={{ border: "1px solid " + hairline, borderRadius: brand.radius }}
              role="status"
            >
              <div className="flex items-center gap-2" style={{ fontSize: 15, fontWeight: 600 }}>
                <Icons.Clock size={16} aria-hidden="true" />
                Pending clinical review
              </div>
              <p
                style={{ fontSize: 28, fontWeight: 700, lineHeight: 1.2 }}
                className="tabular-nums"
              >
                {LISTS.length} of {LISTS.length} lists
              </p>
              <p style={{ fontSize: 13, color: "var(--brand-fg-muted)" }} className="tabular-nums">
                {allCodes} codes in total. None are validated clinical content. A clinical
                informaticist should confirm each one before the rules are tuned.
              </p>
            </div>

            <div className="flex flex-col gap-3">
              <Label htmlFor="cl-search" style={{ fontSize: 13, fontWeight: 600 }}>
                Find a code or a signal
              </Label>
              <div className="relative">
                <span
                  className="pointer-events-none absolute left-4 top-1/2 -translate-y-1/2"
                  style={{ color: "var(--brand-fg-muted)" }}
                >
                  <Icons.Search size={16} aria-hidden="true" />
                </span>
                <Input
                  id="cl-search"
                  value={query}
                  onChange={(e) => setQuery(e.target.value)}
                  placeholder="M54, uveitis, CRP"
                  style={{
                    borderRadius: brand.radius,
                    paddingLeft: 40,
                    fontSize: 15,
                    minHeight: 44,
                    border: "1px solid " + hairline,
                  }}
                />
              </div>
            </div>

            <div className="flex flex-col gap-3">
              <Tabs tabs={TABS} active={tab} onChange={setTab} />
              <p
                style={{ fontSize: 13, color: "var(--brand-fg-muted)" }}
                className="tabular-nums"
                aria-live="polite"
              >
                Showing {total} of {allCodes} codes
              </p>
            </div>

            <div className="flex flex-wrap items-center gap-2">
              <button
                type="button"
                onClick={reload}
                disabled={loading}
                className="cl-btn cl-focus inline-flex items-center gap-2"
                style={{
                  backgroundColor: brand.primaryColor,
                  color: "var(--brand-bg)",
                  borderRadius: 9999,
                  padding: "12px 24px",
                  minHeight: 44,
                  fontSize: 15,
                  fontWeight: 600,
                }}
              >
                <Icons.Download size={16} aria-hidden="true" />
                {loading ? "Reading lists" : "Reload code lists"}
              </button>
              <button
                type="button"
                onClick={() => navigate("case")}
                className="cl-btn cl-focus inline-flex items-center gap-2"
                style={{ ...pill, minHeight: 44, padding: "12px 24px", fontSize: 15 }}
              >
                <Icons.ArrowLeft size={16} aria-hidden="true" />
                Back to case summary
              </button>
            </div>

            <p style={{ fontSize: 13, color: "var(--brand-fg-muted)" }}>
              Lists live in one configuration file, so a changed code shows here without any edit to
              the rule logic. All data on this screen is synthetic.
            </p>
          </div>
        </section>

        {/* Right columns: the lists */}
        <section
          className="flex flex-col gap-6 lg:col-span-2"
          aria-label="Code lists"
          aria-busy={loading}
        >
          {loading &&
            [0, 1, 2].map((i) => (
              <div
                key={i}
                className="flex flex-col gap-4 p-6"
                style={{ border: "1px solid " + hairline, borderRadius: brand.radius }}
                aria-hidden="true"
              >
                <div
                  className="cl-skel"
                  style={{
                    height: 24,
                    width: "40%",
                    borderRadius: 9999,
                    backgroundColor: hairline,
                  }}
                />
                <div
                  className="cl-skel"
                  style={{
                    height: 16,
                    width: "70%",
                    borderRadius: 9999,
                    backgroundColor: hairline,
                  }}
                />
                <div
                  className="cl-skel"
                  style={{ height: 40, borderRadius: 9999, backgroundColor: hairline }}
                />
                <div
                  className="cl-skel"
                  style={{ height: 40, borderRadius: 9999, backgroundColor: hairline }}
                />
              </div>
            ))}

          {!loading && visible.length === 0 && (
            <div
              className="flex flex-col items-center gap-4 p-10 text-center"
              style={{ border: "1px solid " + hairline, borderRadius: brand.radius }}
            >
              <Empty
                title="No code matches that search"
                description={
                  "Nothing in " +
                  (tab === "all" ? "any list" : "the " + tab + " lists") +
                  " matches “" +
                  query +
                  "”. Try a code prefix such as M54, or a signal such as uveitis."
                }
              />
              <button
                type="button"
                onClick={() => {
                  setQuery("");
                  setTab("all");
                }}
                className="cl-btn cl-focus"
                style={{ ...pill, minHeight: 44, padding: "12px 24px", fontSize: 15 }}
              >
                Clear search and filters
              </button>
            </div>
          )}

          {!loading &&
            visible.map((l) => (
              <article
                key={l.id}
                className="cl-in flex flex-col gap-5 p-6"
                style={{ border: "1px solid " + hairline, borderRadius: brand.radius }}
                aria-labelledby={"cl-h-" + l.id}
              >
                <header className="flex flex-col gap-3">
                  <div className="flex flex-wrap items-center gap-2">
                    <span style={{ ...pill, fontWeight: 600 }}>{l.system}</span>
                    <span
                      className="inline-flex items-center gap-2"
                      style={{
                        ...pill,
                        backgroundColor: brand.primaryColor,
                        color: "var(--brand-bg)",
                        borderColor: brand.primaryColor,
                        fontWeight: 600,
                      }}
                    >
                      <Icons.Clock size={14} aria-hidden="true" />
                      Pending clinical review
                    </span>
                  </div>
                  <h2
                    id={"cl-h-" + l.id}
                    style={{ fontSize: 24, fontWeight: 700, lineHeight: 1.2 }}
                  >
                    {l.name}
                  </h2>
                  <p style={{ color: "var(--brand-fg-muted)" }}>{l.feeds}</p>
                </header>

                <div className="overflow-x-auto">
                  <Table className="w-full tabular-nums" style={{ fontSize: 15 }}>
                    <THead>
                      <TR>
                        <TH
                          style={{
                            fontSize: 13,
                            textAlign: "left",
                            padding: "8px 16px 8px 0",
                            whiteSpace: "nowrap",
                          }}
                        >
                          Code
                        </TH>
                        <TH style={{ fontSize: 13, textAlign: "left", padding: "8px 16px" }}>
                          Description
                        </TH>
                        <TH
                          style={{
                            fontSize: 13,
                            textAlign: "left",
                            padding: "8px 0 8px 16px",
                            whiteSpace: "nowrap",
                          }}
                        >
                          Rule signal
                        </TH>
                      </TR>
                    </THead>
                    <TBody>
                      {l.codes.map((c) => (
                        <TR key={c.code} style={{ borderTop: "1px solid " + hairline }}>
                          <TD
                            style={{
                              padding: "12px 16px 12px 0",
                              fontWeight: 600,
                              whiteSpace: "nowrap",
                            }}
                          >
                            {c.code}
                          </TD>
                          <TD style={{ padding: "12px 16px", minWidth: 220 }}>{c.desc}</TD>
                          <TD
                            style={{
                              padding: "12px 0 12px 16px",
                              color: "var(--brand-fg-muted)",
                              whiteSpace: "nowrap",
                            }}
                          >
                            {c.used}
                          </TD>
                        </TR>
                      ))}
                    </TBody>
                  </Table>
                </div>

                <footer className="flex flex-wrap items-center justify-between gap-3">
                  <p
                    style={{ fontSize: 13, color: "var(--brand-fg-muted)" }}
                    className="tabular-nums"
                  >
                    Family {l.family}. Last changed {l.edited}.
                  </p>
                  <button
                    type="button"
                    onClick={() => copyList(l)}
                    className="cl-btn cl-focus inline-flex items-center gap-2"
                    style={{ ...pill, minHeight: 44, padding: "12px 24px", fontSize: 15 }}
                    aria-label={"Copy the " + l.codes.length + " codes in " + l.name}
                  >
                    {copied === l.id ? (
                      <Icons.Check size={16} aria-hidden="true" />
                    ) : (
                      <Icons.FileText size={16} aria-hidden="true" />
                    )}
                    {copied === l.id ? "Copied" : "Copy codes"}
                  </button>
                </footer>
              </article>
            ))}
        </section>
      </div>
    </div>
  );
}
