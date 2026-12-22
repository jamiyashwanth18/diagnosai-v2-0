import { useEffect, useRef, useState } from "react";
import { useSearchParams } from "react-router-dom";

import { api } from "@/api/client";
import type { components } from "@/api/schema";

type TimelineData = components["schemas"]["TimelineResponse"];

const FAILED = "The timeline could not be loaded.";

function errorText(error: unknown): string {
  const detail = (error as { detail?: unknown } | undefined)?.detail;
  return typeof detail === "string" ? detail : FAILED;
}

export default function Screen() {
  const [params] = useSearchParams();
  const [patientId, setPatientId] = useState<string | null>(params.get("patient"));
  const focus = params.get("focus") ?? undefined;
  const [order, setOrder] = useState<"asc" | "desc">("desc");
  const [data, setData] = useState<TimelineData | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (patientId) return;
    let live = true;
    api
      .GET("/sessions/current")
      .then((res) => {
        if (!live) return;
        if (res.data?.patient) setPatientId(res.data.patient);
        else {
          setError(errorText(res.error));
          setLoading(false);
        }
      })
      .catch(() => {
        if (live) {
          setError(FAILED);
          setLoading(false);
        }
      });
    return () => {
      live = false;
    };
  }, [patientId]);

  useEffect(() => {
    if (!patientId) return;
    let live = true;
    setLoading(true);
    setError(null);
    api
      .GET("/patients/{patient_id}/timeline", {
        params: { path: { patient_id: patientId }, query: { order, focus } },
      })
      .then((res) => {
        if (!live) return;
        if (res.data) setData(res.data);
        else {
          setData(null);
          setError(errorText(res.error));
        }
      })
      .catch(() => {
        if (live) setError(FAILED);
      })
      .finally(() => {
        if (live) setLoading(false);
      });
    return () => {
      live = false;
    };
  }, [patientId, order, focus]);

  const focusedRef = useRef<HTMLLIElement>(null);
  useEffect(() => {
    if (data && !loading) focusedRef.current?.scrollIntoView?.({ block: "center" });
  }, [data, loading]);

  return (
    <div className="mx-auto w-full max-w-2xl px-4 py-6">
      <h1 className="text-2xl font-semibold">Your health story</h1>
      <label className="mt-4 flex flex-col gap-1 text-sm">
        Order by date
        <select
          className="min-h-11 w-full rounded border px-3"
          value={order}
          onChange={(e) => setOrder(e.target.value as "asc" | "desc")}
        >
          <option value="desc">Newest first</option>
          <option value="asc">Oldest first</option>
        </select>
      </label>
      {loading ? <p role="status">Loading your timeline…</p> : null}
      {error ? <p role="alert">{error}</p> : null}
      {data && !loading && data.items.length === 0 ? <p>No records or claims yet.</p> : null}
      {data && data.items.length > 0 ? (
        <ol className="mt-4 flex flex-col gap-3">
          {data.items.map((item) => (
            <li
              key={item.id}
              ref={item.focused ? focusedRef : undefined}
              className={`min-w-0 rounded border p-3 break-words ${
                item.focused ? "border-2 bg-yellow-50" : ""
              }`}
              aria-current={item.focused ? "true" : undefined}
            >
              <p className="text-sm font-semibold">{item.itemDate}</p>
              <p>{item.description}</p>
              {item.provider ? <p className="text-sm">{item.provider}</p> : null}
              <p className="text-xs">{item.sourceTag}</p>
            </li>
          ))}
        </ol>
      ) : null}
    </div>
  );
}
