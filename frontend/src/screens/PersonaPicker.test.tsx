import { render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";

import { api } from "@/api/client";
import { apiError, apiOk } from "@/api/test-responses";

import PersonaPicker from "./PersonaPicker";

vi.mock("@/api/client", () => ({ api: { GET: vi.fn(), POST: vi.fn() } }));

const names = ["Marcus", "Priya", "Hannah", "Maya", "Luis", "Dana"];
const patients = names.map((name, i) => ({
  name,
  synthHeroId: `synth-hero-0${i + 1}`,
  available: name !== "Dana",
  unavailableReason: name === "Dana" ? "claims file missing" : null,
}));

function renderIt() {
  return render(
    <MemoryRouter>
      <PersonaPicker />
    </MemoryRouter>,
  );
}

describe("PersonaPicker", () => {
  it("[AC-005] lists six personas with name and synth-hero id", async () => {
    vi.mocked(api.GET).mockResolvedValue(
      apiOk({ patients, roles: [{ key: "pcp", label: "Dr. Patel" }] }),
    );
    renderIt();
    for (const p of patients) {
      expect(await screen.findByText(p.name)).toBeTruthy();
      expect(screen.getAllByText(new RegExp(p.synthHeroId)).length).toBeGreaterThan(0);
    }
  });

  it("[AC-007] shows the reason for an unavailable persona", async () => {
    vi.mocked(api.GET).mockResolvedValue(apiOk({ patients, roles: [] }));
    renderIt();
    expect(await screen.findByText("claims file missing")).toBeTruthy();
    expect(screen.getByText("Unavailable")).toBeTruthy();
  });

  it("[AC-006] offers to open an available persona's case", async () => {
    vi.mocked(api.GET).mockResolvedValue(apiOk({ patients, roles: [] }));
    renderIt();
    const btn = await screen.findByRole("button", { name: /Marcus/ });
    btn.click();
    expect(await screen.findByText("Open Marcus's health story")).toBeTruthy();
  });

  it("[AC-001] creates a session without a password when a persona is chosen", async () => {
    vi.mocked(api.GET).mockResolvedValue(apiOk({ patients, roles: [] }));
    vi.mocked(api.POST).mockResolvedValue(
      apiOk({
        token: "t",
        role: "patient",
        persona: "synth-hero-01",
        patient: null,
        expiresAt: "",
      }),
    );
    renderIt();
    (await screen.findByRole("button", { name: /Marcus/ })).click();
    (await screen.findByText("Open Marcus's health story")).click();
    await waitFor(() =>
      expect(api.POST).toHaveBeenCalledWith("/sessions", { body: { persona: "synth-hero-01" } }),
    );
    expect(screen.queryByLabelText(/password/i)).toBeNull();
  });

  it("[AC-005] shows an error when the list fails", async () => {
    vi.mocked(api.GET).mockResolvedValue(apiError({ detail: [] }, 500));
    renderIt();
    expect(await screen.findByRole("alert")).toBeTruthy();
  });
});
