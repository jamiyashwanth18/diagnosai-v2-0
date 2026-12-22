import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";

import { api } from "@/api/client";
import { apiOk } from "@/api/test-responses";

import App from "./App";

vi.mock("@/api/client", () => ({ api: { GET: vi.fn(), POST: vi.fn(), DELETE: vi.fn() } }));

describe("App", () => {
  it("renders without crashing and shows the first screen's nav link", () => {
    vi.mocked(api.GET).mockResolvedValue(apiOk({ patients: [], roles: [] }));
    render(
      <MemoryRouter>
        <App />
      </MemoryRouter>,
    );
    // getAllByText, not getByText: the first screen's page content may repeat
    // the text its nav link carries, and two matches must not fail the smoke test.
    expect(screen.getAllByText("Persona picker").length).toBeGreaterThan(0);
  });

  it("[AC-057] shows the synthetic data notice", () => {
    vi.mocked(api.GET).mockResolvedValue(apiOk({ patients: [], roles: [] }));
    render(
      <MemoryRouter initialEntries={["/timeline"]}>
        <App />
      </MemoryRouter>,
    );
    expect(screen.getByRole("note").textContent).toMatch(/synthetic/i);
  });

  it("[AC-067] refuses a patient persona that opens a clinician page", async () => {
    vi.mocked(api.GET).mockImplementation(((path: string) =>
      Promise.resolve(
        path === "/sessions/current"
          ? apiOk({ role: "patient" })
          : apiOk({ patients: [], roles: [] }),
      )) as never);
    render(
      <MemoryRouter initialEntries={["/patients"]}>
        <App />
      </MemoryRouter>,
    );
    expect(await screen.findByText(/Access refused/)).toBeTruthy();
  });
});
