import { fireEvent, render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { api } from "@/api/client";
import { apiError, apiOk } from "@/api/test-responses";

import Timeline from "./Timeline";

vi.mock("@/api/client", () => ({ api: { GET: vi.fn() } }));

const item = (id: string, itemDate: string, description: string, provider: string | null) => ({
  id,
  itemDate,
  description,
  provider,
  sourceTag: "Record",
  focused: false,
});

const body = (order: "asc" | "desc") => ({
  patientId: "synth-hero-01",
  patientName: "Marcus",
  synthetic: true,
  order,
  items: [
    item("a", "2024-05-21", "Orthopedic visit", "Northgate Orthopedics"),
    item("b", "2023-03-14", "Lab result", null),
  ],
});

function renderIt() {
  return render(
    <MemoryRouter initialEntries={["/timeline?patient=synth-hero-01"]}>
      <Timeline />
    </MemoryRouter>,
  );
}

describe("Timeline", () => {
  beforeEach(() => vi.mocked(api.GET).mockReset());

  it("[AC-016] shows items in the labeled order and asks again when it changes", async () => {
    vi.mocked(api.GET).mockResolvedValue(apiOk(body("desc")) as never);
    renderIt();
    expect(await screen.findByText("Orthopedic visit")).toBeTruthy();
    expect(screen.getByText("Newest first")).toBeTruthy();
    fireEvent.change(screen.getByLabelText("Order by date"), { target: { value: "asc" } });
    expect(
      vi.mocked(api.GET).mock.calls.some((c) => JSON.stringify(c[1]).includes('"order":"asc"')),
    ).toBe(true);
  });

  it("[AC-017] shows date, description and provider where known", async () => {
    vi.mocked(api.GET).mockResolvedValue(apiOk(body("desc")) as never);
    renderIt();
    expect(await screen.findByText("2024-05-21")).toBeTruthy();
    expect(screen.getByText("Northgate Orthopedics")).toBeTruthy();
    expect(screen.getByText("Lab result")).toBeTruthy();
  });

  it("[AC-018] lays the list out in one wrapping column", async () => {
    vi.mocked(api.GET).mockResolvedValue(apiOk(body("desc")) as never);
    renderIt();
    const list = (await screen.findByText("Orthopedic visit")).closest("ol");
    expect(list?.className).toContain("flex-col");
  });

  it("[AC-016] shows the server's error", async () => {
    vi.mocked(api.GET).mockResolvedValue(
      apiError({ detail: "A patient can open only their own timeline." }) as never,
    );
    renderIt();
    expect(await screen.findByText("A patient can open only their own timeline.")).toBeTruthy();
  });
});
