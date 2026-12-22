import { useEffect, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";

import { api } from "@/api/client";
import type { components } from "@/api/schema";
import { useNavigate } from "@/lib/navigate";

type CaseData = components["schemas"]["CaseSummaryResponse"];
type Evidence = components["schemas"]["EvidenceItemRead"];

type Criterion = CaseData["criteria"][number] & {
  status?: "met" | "not_met" | "missing_data";
};

const STATUS_TEXT = { met: "Met", not_met: "Not met", missing_data: "Missing data" } as const;

const DEFAULT_PATIENT = "synth-hero-01";

function EvidenceList({ items }: { items: Evidence[] }) {
  if (items.length === 0) return <p>None recorded.</p>;
  return (
    <ul className="list-disc pl-5">
      {items.map((e, i) => (
        <li key={i}>
          <details>
            <summary>
              {e.label}
              {e.date ? ` (${e.date})` : ""}
            </summary>
            <p>Source: {e.source}</p>
            {e.detail ? <p>{e.detail}</p> : null}
          </details>
        </li>
      ))}
    </ul>
  );
}

function TopEvidenceList({ items, patientId }: { items: Evidence[]; patientId: string }) {
  if (items.length === 0) return null;
  return (
    <ol className="list-decimal pl-5" data-testid="top-evidence">
      {items.map((e, i) => (
        <li key={i}>
          <span>{e.label}</span>
          {e.date ? <span> ({e.date})</span> : null}{" "}
          <span className="rounded border px-1 text-xs">{e.source}</span>
          {e.timelineItemId ? (
            <>
              {" "}
              <Link
                className="underline"
                to={`/timeline?patient=${encodeURIComponent(patientId)}&focus=${encodeURIComponent(e.timelineItemId)}`}
              >
                View source
              </Link>
            </>
          ) : null}
        </li>
      ))}
    </ol>
  );
}

function Section({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <section className="mt-6">
      <h2 className="text-lg font-semibold">{title}</h2>
      {children}
    </section>
  );
}

export default function Screen() {
  const navigate = useNavigate();
  const [params] = useSearchParams();
  const patientId = params.get("patient") ?? DEFAULT_PATIENT;
  const [data, setData] = useState<CaseData | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let live = true;
    setLoading(true);
    setError(null);
    api
      .GET("/clinician/patients/{patient_id}/case", { params: { path: { patient_id: patientId } } })
      .then((res) => {
        if (!live) return;
        if (res.data) setData(res.data);
        else {
          setData(null);
          const err = res.error as { detail?: unknown } | undefined;
          setError(typeof err?.detail === "string" ? err.detail : "The case could not be loaded.");
        }
      })
      .catch(() => {
        if (live) setError("The case could not be loaded.");
      })
      .finally(() => {
        if (live) setLoading(false);
      });
    return () => {
      live = false;
    };
  }, [patientId]);

  return (
    <div className="mx-auto w-full max-w-4xl px-4 py-6">
      <button type="button" className="mb-4" onClick={() => navigate("patients")}>
        Back to patient list
      </button>
      <h1 className="text-2xl font-semibold">Case summary</h1>
      {loading ? <p role="status">Loading the case…</p> : null}
      {error ? <p role="alert">{error}</p> : null}
      {data ? (
        <>
          <section className="mt-4 rounded border p-4" aria-label="Risk tier">
            <p className="text-sm">{data.patientName}</p>
            <p className="text-3xl font-semibold">{data.tierBlock.tier}</p>
            <p>{data.tierBlock.reason}</p>
          </section>
          <Section title="Top evidence">
            <TopEvidenceList items={data.topEvidence.slice(0, 5)} patientId={patientId} />
          </Section>
          <div className="grid gap-4 md:grid-cols-2">
            <Section title="Evidence for">
              <EvidenceList items={data.evidenceFor} />
            </Section>
            <Section title="Evidence against">
              {data.evidenceAgainst.length === 0 ? (
                <p>None was found.</p>
              ) : (
                <EvidenceList items={data.evidenceAgainst} />
              )}
            </Section>
          </div>
          <Section title="Conflicting labels">
            {data.conflictingLabels.length === 0 ? (
              <p>None recorded.</p>
            ) : (
              data.conflictingLabels.map((c, i) => (
                <div key={i} className="mt-2">
                  <p className="font-medium">
                    {c.label}
                    {c.date ? ` (${c.date})` : ""}
                  </p>
                  <p>Source: {c.source}</p>
                  <p>{c.explanation}</p>
                </div>
              ))
            )}
          </Section>
          {data.summaryNotes.length > 0 ? (
            <Section title="Summary">
              <ul className="list-disc pl-5">
                {data.summaryNotes.map((n) => (
                  <li key={n}>{n}</li>
                ))}
              </ul>
            </Section>
          ) : null}
          <Section title="Criteria met or missing">
            <ul className="list-disc pl-5">
              {data.criteria.map((criterion) => {
                const c = criterion as Criterion;
                const status = c.status ?? (c.met ? "met" : "not_met");
                return (
                  <li key={c.criterionKey} data-status={status}>
                    {c.label}: {STATUS_TEXT[status]}
                    {status === "met"
                      ? c.cited.map((s, i) => {
                          const id = (s.timelineItemId ?? s.timeline_item_id) as string | undefined;
                          const name = String(s.label ?? s.source ?? "Source");
                          return (
                            <a
                              key={i}
                              className="ml-2 underline"
                              href={
                                id
                                  ? `/timeline?patient=${encodeURIComponent(patientId)}&focus=${encodeURIComponent(id)}`
                                  : "/timeline"
                              }
                            >
                              Source: {name}
                            </a>
                          );
                        })
                      : null}
                  </li>
                );
              })}
            </ul>
            {data.spartanPoints != null ? (
              <p>
                SPARTAN-style points: {data.spartanPoints}
                {data.spartanThreshold != null
                  ? `. The referral threshold is ${data.spartanThreshold} points.`
                  : ""}
              </p>
            ) : null}
            {data.alternative ? <p>{data.alternative}</p> : null}
            {data.whatWeNeed.length > 0 ? (
              <>
                <h3 className="font-semibold">What we need</h3>
                <ul className="list-disc pl-5">
                  {data.whatWeNeed.map((w) => (
                    <li key={w}>{w}</li>
                  ))}
                </ul>
              </>
            ) : null}
          </Section>
          <Section title="Suggested workup">
            <p className="text-sm">
              These are suggestions for you to consider. You decide the next steps.
            </p>
            {data.suggestedWorkup.length === 0 ? (
              <p>No suggestions.</p>
            ) : (
              <ul className="list-disc pl-5">
                {data.suggestedWorkup.map((w, i) => (
                  <li key={i}>
                    <span className="font-medium">Consider: {w.text}</span>
                    {w.reason ? <p>Why: {w.reason}</p> : null}
                  </li>
                ))}
              </ul>
            )}
          </Section>
          <p className="mt-6 text-sm">{data.disclaimer}</p>
        </>
      ) : null}
    </div>
  );
}
