// @ts-nocheck -- generated from the approved design under its JS runtime contract; not hand-written TypeScript.
/* eslint-disable @typescript-eslint/no-unused-vars */
import React from "react";
import { useLocation } from "react-router-dom";

import * as UI from "@/lib/ui";
import { Icons } from "@/lib/icons";
import { brand } from "@/lib/brand";
import { useNavigate } from "@/lib/navigate";
import { api } from "@/api/client";
import { setSessionToken } from "@/lib/api";

const { Switch, Avatar } = UI;

const { Check, FileText, ArrowRight, AlertCircle } = Icons;

const LINE = "1px solid color-mix(in srgb, var(--brand-fg) 20%, transparent)";

function SkeletonCard() {
  return (
    <div
      className="flex items-center gap-4 p-6 yh-pulse"
      style={{ border: LINE, borderRadius: 40, minHeight: 112 }}
    >
      <div
        style={{
          width: 40,
          height: 40,
          borderRadius: 9999,
          background: "color-mix(in srgb, var(--brand-fg) 12%, transparent)",
        }}
      />
      <div className="flex-1">
        <div
          style={{
            height: 12,
            width: "50%",
            borderRadius: 9999,
            background: "color-mix(in srgb, var(--brand-fg) 12%, transparent)",
          }}
        />
        <div
          className="mt-2"
          style={{
            height: 12,
            width: "75%",
            borderRadius: 9999,
            background: "color-mix(in srgb, var(--brand-fg) 8%, transparent)",
          }}
        />
      </div>
    </div>
  );
}

function PersonaCard({
  name,
  subtitle,
  selected,
  onSelect,
  continueLabel,
  onContinue,
  onClear,
  note,
}) {
  return (
    <li
      className="yh-card flex flex-col"
      style={{
        border: LINE,
        borderRadius: 40,
        backgroundColor: selected ? brand.primaryColor : "transparent",
        color: selected ? "var(--brand-bg)" : "var(--brand-fg)",
      }}
    >
      <button
        type="button"
        onClick={onSelect}
        aria-pressed={selected}
        className="yh-focus flex w-full items-center gap-4 p-6 text-left"
        style={{ borderRadius: 40, minHeight: 44, background: "transparent", color: "inherit" }}
      >
        <Avatar name={name} className="shrink-0" />
        <span className="flex-1 min-w-0">
          <span className="block" style={{ fontSize: 24, fontWeight: 600, lineHeight: 1.2 }}>
            {name}
          </span>
          <span
            className="block mt-1"
            style={{
              fontSize: 13,
              color: selected ? "inherit" : "var(--brand-fg-muted)",
              opacity: selected ? 0.8 : 1,
            }}
          >
            {subtitle}
          </span>
        </span>
        <span
          className="flex items-center justify-center shrink-0"
          style={{
            width: 24,
            height: 24,
            borderRadius: 9999,
            border: selected ? "1px solid var(--brand-bg)" : LINE,
            backgroundColor: selected ? "var(--brand-bg)" : "transparent",
            color: brand.primaryColor,
          }}
        >
          {selected ? <Check className="w-4 h-4" aria-hidden="true" /> : null}
          <span className="sr-only">{selected ? "Selected" : "Not selected"}</span>
        </span>
      </button>
      {selected ? (
        <div className="yh-reveal flex flex-col gap-3 px-6 pb-6">
          {note ? <p style={{ fontSize: 13, opacity: 0.8 }}>{note}</p> : null}
          <div className="flex flex-wrap items-center gap-2">
            <button
              type="button"
              onClick={onContinue}
              className="yh-focus yh-btn inline-flex items-center gap-2 px-6"
              style={{
                minHeight: 44,
                borderRadius: 9999,
                fontSize: 15,
                fontWeight: 600,
                backgroundColor: "var(--brand-bg)",
                color: brand.primaryColor,
              }}
            >
              {continueLabel}
              <ArrowRight className="w-4 h-4" aria-hidden="true" />
            </button>
            <button
              type="button"
              onClick={onClear}
              className="yh-focus yh-btn px-4"
              style={{
                minHeight: 44,
                borderRadius: 9999,
                fontSize: 15,
                color: "inherit",
                border: "1px solid var(--brand-bg)",
              }}
            >
              Clear choice
            </button>
          </div>
        </div>
      ) : null}
    </li>
  );
}

export default function Screen() {
  const navigate = useNavigate();
  const refused = useLocation().state?.refused === true;
  const [loaded, setLoaded] = React.useState(false);
  const [selected, setSelected] = React.useState(null);
  const [recheck, setRecheck] = React.useState("idle");
  const [data, setData] = React.useState({ patients: [], roles: [] });
  const [loadError, setLoadError] = React.useState("");
  const [reloadKey, setReloadKey] = React.useState(0);
  const [startError, setStartError] = React.useState("");

  const start = async (persona, route) => {
    const res = await api.POST("/sessions", { body: { persona } });
    if (res.data) {
      setSessionToken(res.data.token);
      navigate(route);
    } else {
      setStartError("This persona could not be started.");
    }
  };

  React.useEffect(() => {
    let live = true;
    api.GET("/personas").then((res) => {
      if (!live) return;
      if (res.data) {
        setData(res.data);
        setLoadError("");
      } else {
        setLoadError("The persona list could not be loaded.");
      }
      setLoaded(true);
      setRecheck((r) => (r === "checking" ? "done" : r));
    });
    return () => {
      live = false;
    };
  }, [reloadKey]);

  const PATIENTS = data.patients.map((p) => ({
    id: p.synthHeroId,
    name: p.name,
    available: p.available,
    reason: p.unavailableReason || "This persona's files could not be loaded.",
  }));
  const CLINICIANS = data.roles.map((r) => ({ id: r.key, name: r.label, title: "Clinician" }));

  const selectedName = (() => {
    const p = PATIENTS.find((x) => x.id === selected);
    if (p) return p.name;
    const c = CLINICIANS.find((x) => x.id === selected);
    return c ? c.name : null;
  })();

  return (
    <div
      style={{
        fontFamily: brand.fontBody,
        backgroundColor: "var(--brand-bg)",
        color: "var(--brand-fg)",
        fontSize: 15,
        lineHeight: 1.5,
      }}
    >
      <style>{`
        .yh-focus:focus-visible { outline: 2px solid var(--brand-fg); outline-offset: 2px; }
        .yh-card { transition: background-color 300ms ease, color 300ms ease, border-color 300ms ease; }
        .yh-card:hover { border-color: var(--brand-fg) !important; }
        .yh-btn { transition: opacity 180ms ease, transform 180ms ease; }
        .yh-btn:hover { opacity: 0.85; }
        .yh-btn:active { transform: scale(0.98); }
        .yh-btn:disabled { opacity: 0.5; cursor: not-allowed; }
        .yh-reveal { animation: yh-in 300ms ease both; }
        .yh-pulse { animation: yh-pulse 500ms ease-in-out infinite alternate; }
        @keyframes yh-in { from { opacity: 0; transform: translateY(-8px); } to { opacity: 1; transform: none; } }
        @keyframes yh-pulse { from { opacity: 1; } to { opacity: 0.5; } }
        @media (prefers-reduced-motion: reduce) {
          .yh-card, .yh-btn { transition: none; }
          .yh-reveal, .yh-pulse { animation: none; }
        }
      `}</style>

      <div className="mx-auto w-full" style={{ maxWidth: 1440 }}>
        <header
          className="flex flex-col gap-6 p-6 lg:flex-row lg:items-end lg:justify-between"
          style={{ paddingTop: 40, paddingBottom: 24 }}
        >
          <div className="max-w-2xl">
            <h1 style={{ fontSize: 28, fontWeight: 600, lineHeight: 1.2 }}>
              Who is using the demo?
            </h1>
            <p className="mt-2" style={{ color: "var(--brand-fg-muted)" }}>
              Choose a patient to see their health story, or a clinician to see the patient list. No
              password is asked and none is stored.
            </p>
          </div>
          <p
            role="note"
            className="inline-flex items-center gap-2 self-start px-4"
            style={{ minHeight: 44, borderRadius: 9999, border: LINE, fontSize: 13 }}
          >
            <AlertCircle className="w-4 h-4 shrink-0" aria-hidden="true" />
            All data here is synthetic. No real patient information.
          </p>
        </header>

        <div className="sr-only" role="status" aria-live="polite">
          {selectedName ? selectedName + " selected." : "No persona selected."}
        </div>

        <main className="flex flex-col gap-10 px-6 pb-10">
          {refused ? (
            <p role="alert">Access refused. A patient persona cannot open a clinician page.</p>
          ) : null}
          {startError ? <p role="alert">{startError}</p> : null}
          <section aria-labelledby="patients-h">
            <div className="mb-4 flex flex-col gap-1">
              <h2 id="patients-h" style={{ fontSize: 24, fontWeight: 600, lineHeight: 1.2 }}>
                Patients
              </h2>
              <p style={{ fontSize: 13, color: "var(--brand-fg-muted)" }}>
                A patient persona opens only that patient's own records and insurance claims.
              </p>
            </div>

            {!loaded ? (
              <div aria-busy="true" aria-label="Loading personas">
                <ul className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
                  {[0, 1, 2, 3, 4, 5].map((i) => (
                    <li key={i}>
                      <SkeletonCard />
                    </li>
                  ))}
                </ul>
              </div>
            ) : (
              <ul className="grid grid-cols-1 items-start gap-4 sm:grid-cols-2 lg:grid-cols-3">
                {loadError ? <li role="alert">{loadError}</li> : null}
                {PATIENTS.map((p) =>
                  p.available ? (
                    <PersonaCard
                      key={p.id}
                      name={p.name}
                      subtitle={"Patient, " + p.id}
                      selected={selected === p.id}
                      onSelect={() => setSelected(p.id)}
                      onClear={() => setSelected(null)}
                      continueLabel={"Open " + p.name + "'s health story"}
                      onContinue={() => start(p.id, "timeline")}
                    />
                  ) : (
                    <li
                      key={p.id}
                      className="flex flex-col gap-3 p-6"
                      style={{ border: "1px dashed var(--brand-fg-muted)", borderRadius: 40 }}
                    >
                      <div className="flex items-center gap-4">
                        <Avatar name={p.name} className="shrink-0 opacity-50" />
                        <div className="flex-1 min-w-0">
                          <h3
                            style={{
                              fontSize: 24,
                              fontWeight: 600,
                              lineHeight: 1.2,
                              color: "var(--brand-fg-muted)",
                            }}
                          >
                            {p.name}
                          </h3>
                          <p style={{ fontSize: 13, color: "var(--brand-fg-muted)" }}>
                            Patient, {p.id}
                          </p>
                        </div>
                        <span
                          className="inline-flex shrink-0 items-center gap-2 px-3"
                          style={{
                            minHeight: 24,
                            borderRadius: 9999,
                            border: LINE,
                            fontSize: 13,
                            fontWeight: 600,
                          }}
                        >
                          <AlertCircle className="w-4 h-4" aria-hidden="true" />
                          Unavailable
                        </span>
                      </div>
                      <p style={{ fontSize: 13 }}>
                        <span style={{ fontWeight: 600 }}>Why: </span>
                        {p.reason}
                      </p>
                      <div className="flex flex-wrap items-center gap-3">
                        <button
                          type="button"
                          onClick={() => {
                            setRecheck("checking");
                            setReloadKey((k) => k + 1);
                          }}
                          disabled={recheck === "checking"}
                          className="yh-focus yh-btn px-6"
                          style={{
                            minHeight: 44,
                            borderRadius: 9999,
                            fontSize: 15,
                            fontWeight: 600,
                            border: "1px solid var(--brand-fg)",
                            color: "var(--brand-fg)",
                            background: "transparent",
                          }}
                        >
                          {recheck === "checking" ? "Checking files..." : "Check files again"}
                        </button>
                        <span
                          role="status"
                          style={{ fontSize: 13, color: "var(--brand-fg-muted)" }}
                        >
                          {recheck === "done" ? "Checked just now." : ""}
                        </span>
                      </div>
                    </li>
                  ),
                )}
              </ul>
            )}
          </section>

          <section aria-labelledby="clinicians-h">
            <div className="mb-4 flex flex-col gap-1">
              <h2 id="clinicians-h" style={{ fontSize: 24, fontWeight: 600, lineHeight: 1.2 }}>
                Clinicians
              </h2>
              <p style={{ fontSize: 13, color: "var(--brand-fg-muted)" }}>
                A clinician role opens the list of the six hero patients. Clinician sign-in is a
                stub.
              </p>
            </div>
            {!loaded ? (
              <ul
                className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3"
                aria-hidden="true"
              >
                <li>
                  <SkeletonCard />
                </li>
                <li>
                  <SkeletonCard />
                </li>
              </ul>
            ) : (
              <ul className="grid grid-cols-1 items-start gap-4 sm:grid-cols-2 lg:grid-cols-3">
                {CLINICIANS.map((c) => (
                  <PersonaCard
                    key={c.id}
                    name={c.name}
                    subtitle={c.title}
                    selected={selected === c.id}
                    onSelect={() => setSelected(c.id)}
                    onClear={() => setSelected(null)}
                    continueLabel={"Continue as " + c.name}
                    note="Demo sign-in only. No password is requested."
                    onContinue={() => start(c.id, "patients")}
                  />
                ))}
              </ul>
            )}
          </section>
        </main>

        <footer
          className="flex flex-col gap-3 p-6 sm:flex-row sm:items-center sm:justify-between"
          style={{ borderTop: LINE, paddingTop: 24, paddingBottom: 40 }}
        >
          <p style={{ fontSize: 13, color: "var(--brand-fg-muted)", maxWidth: 640 }}>
            Choosing "Switch persona" anywhere in the app brings you back here, and the previous
            persona's view is closed. This demo connects to no live record system, insurer or health
            portal.
          </p>
          <button
            type="button"
            onClick={() => navigate("code-lists")}
            className="yh-focus yh-btn inline-flex items-center gap-2 self-start px-6"
            style={{
              minHeight: 44,
              borderRadius: 9999,
              fontSize: 15,
              border: LINE,
              color: "var(--brand-fg)",
              background: "transparent",
            }}
          >
            <FileText className="w-4 h-4" aria-hidden="true" />
            View axSpA code lists
          </button>
        </footer>
      </div>
    </div>
  );
}
