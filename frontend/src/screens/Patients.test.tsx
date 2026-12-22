import { render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";

import { api } from "@/api/client";
import { apiError, apiOk } from "@/api/test-responses";

import Patients from "./Patients";

vi.mock("@/api/client", () => ({ api: { GET: vi.fn(), DELETE: vi.fn() } }));

const patients = [
  ["Marcus", "high", false, 84],
  ["Priya", "moderate", false, 72],
  ["Hannah", "moderate", false, 60],
  ["Maya", "high", false, 66],
  ["Luis", null, true, 10],
  ["Dana", "moderate", false, 48],
].map(([name, tier, insufficientHistory, monthsOfHistory], i) => ({
  patientId: `id-${i}`,
  synthHeroId: `synth-hero-0${i + 1}`,
  name: name as string,
  tier: tier as string | null,
  insufficientHistory: insufficientHistory as boolean,
  reason: `Reason for ${name}`,
  monthsOfHistory: monthsOfHistory as number,
}));

function renderIt() {
  return render(
    <MemoryRouter initialEntries={["/patients"]}>
      <Routes>
        <Route path="/patients" element={<Patients />} />
        <Route path="/case" element={<p>case page</p>} />
      </Routes>
    </MemoryRouter>,
  );
}

function rowOf(name: string) {
  return screen.getByRole("heading", { name, level: 2 }).closest("li") as HTMLElement;
}

describe("Clinician patient list", () => {
  it("[AC-055] shows tier, reason and months for each patient", async () => {
    vi.mocked(api.GET).mockResolvedValue(apiOk({ patients }));
    renderIt();
    await screen.findByRole("heading", { name: "Marcus", level: 2 });
    const marcus = rowOf("Marcus");
    expect(marcus.querySelector("[data-tier]")?.getAttribute("data-tier")).toBe("High");
    expect(within(marcus).getByText("Reason for Marcus")).toBeTruthy();
    expect(within(marcus).getByText("84 months")).toBeTruthy();
    const luis = rowOf("Luis");
    expect(luis.querySelector("[data-tier]")?.getAttribute("data-tier")).toBe(
      "Insufficient history",
    );
    expect(within(luis).getByText("10 months")).toBeTruthy();
    expect(screen.getByText(/Showing 6 of 6 patients/)).toBeTruthy();
  });

  it("[AC-055] shows the server error when the list is refused", async () => {
    vi.mocked(api.GET).mockResolvedValue(apiError({ message: "Clinicians only." }));
    renderIt();
    await waitFor(() => expect(screen.getByRole("alert").textContent).toBe("Clinicians only."));
  });

  it("[AC-056] opens the case page when a patient is clicked", async () => {
    vi.mocked(api.GET).mockResolvedValue(apiOk({ patients }));
    renderIt();
    await userEvent.click(await screen.findByRole("button", { name: "Open case for Marcus" }));
    expect(await screen.findByText("case page")).toBeTruthy();
  });
});
