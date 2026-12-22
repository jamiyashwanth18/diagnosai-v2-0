import { useEffect, useState } from "react";
import type React from "react";
import { NavLink, Navigate, Route, Routes, useLocation, useNavigate } from "react-router-dom";

import { api } from "@/api/client";
import { clearSessionToken, getSessionToken } from "@/lib/api";
import SyntheticNotice from "@/lib/synthetic-notice";
import PersonaPicker from "@/screens/PersonaPicker";
import Timeline from "@/screens/Timeline";
import Patients from "@/screens/Patients";
import Case from "@/screens/Case";
import CodeLists from "@/screens/CodeLists";

const navLinkClass = ({ isActive }: { isActive: boolean }) =>
  [
    "block rounded-[var(--brand-radius)] px-3 py-2 text-sm font-medium transition-colors",
    isActive ? "bg-[var(--brand-hover)] text-[var(--brand-fg)]" : "text-[var(--brand-fg-muted)]",
  ].join(" ");

// Clinician pages open only for a clinician persona; a patient persona is refused.
function ClinicianOnly({ children }: { children: React.ReactNode }) {
  const [allowed, setAllowed] = useState<boolean | null>(null);
  useEffect(() => {
    api.GET("/sessions/current").then((res) => setAllowed(res.data?.role === "clinician"));
  }, []);
  if (allowed === null) return null;
  if (!allowed) return <Navigate to="/persona-picker" replace state={{ refused: true }} />;
  return <>{children}</>;
}

export default function App() {
  const location = useLocation();
  const navigate = useNavigate();
  // Restore the signed-in persona's view after a reload.
  useEffect(() => {
    if (!getSessionToken()) return;
    if (location.pathname !== "/" && location.pathname !== "/persona-picker") return;
    api.GET("/sessions/current").then((res) => {
      if (res.data)
        navigate(res.data.role === "patient" ? "/timeline" : "/patients", { replace: true });
      else clearSessionToken();
    });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);
  return (
    <div className="flex min-h-screen">
      <aside
        className="w-56 shrink-0 border-r p-4"
        style={{
          backgroundColor: "var(--brand-surface)",
          borderColor: "var(--brand-border)",
        }}
      >
        <p
          className="mb-4 px-3 text-sm font-semibold"
          style={{ fontFamily: "var(--brand-font-heading)" }}
        >
          {"DiagnosAI v2.0"}
        </p>
        <nav className="flex flex-col gap-1">
          <NavLink to="/persona-picker" className={navLinkClass}>
            {"Persona picker"}
          </NavLink>
          <NavLink to="/timeline" className={navLinkClass}>
            {"Health story timeline"}
          </NavLink>
          <NavLink to="/patients" className={navLinkClass}>
            {"Clinician patient list"}
          </NavLink>
          <NavLink to="/case" className={navLinkClass}>
            {"Case summary"}
          </NavLink>
          <NavLink to="/code-lists" className={navLinkClass}>
            {"axSpA code lists"}
          </NavLink>
        </nav>
      </aside>
      <div className="flex min-w-0 flex-1 flex-col">
        <SyntheticNotice />
        <main className="flex-1 overflow-auto">
          <Routes>
            <Route path="/persona-picker" element={<PersonaPicker />} />
            <Route path="/timeline" element={<Timeline />} />
            <Route
              path="/patients"
              element={
                <ClinicianOnly>
                  <Patients />
                </ClinicianOnly>
              }
            />
            <Route
              path="/case"
              element={
                <ClinicianOnly>
                  <Case />
                </ClinicianOnly>
              }
            />
            <Route path="/code-lists" element={<CodeLists />} />
            <Route path="*" element={<Navigate to="/persona-picker" replace />} />
          </Routes>
        </main>
      </div>
    </div>
  );
}
