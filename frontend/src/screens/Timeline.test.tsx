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

  it("[AC-022] shows no risk score, risk tier or likely disease", async () => {
    vi.mocked(api.GET).mockResolvedValue(apiOk(body("desc")) as never);
    const { container } = renderIt();
    await screen.findByText("Orthopedic visit");
    expect(container.textContent ?? "").not.toMatch(/risk|tier|score|axspa|spondyl/i);
  });

  it("[AC-023] looks the same for a patient who is High on the clinician side", async () => {
    vi.mocked(api.GET).mockResolvedValue(apiOk(body("desc")) as never);
    const first = renderIt();
    await screen.findByText("Orthopedic visit");
    const html = first.container.innerHTML;
    first.unmount();
    vi.mocked(api.GET).mockResolvedValue(
      apiOk({ ...body("desc"), patientId: "synth-hero-02", tier: "High", riskScore: 9 }) as never,
    );
    const second = renderIt();
    await screen.findByText("Orthopedic visit");
    expect(second.container.innerHTML).toBe(html);
  });

  it("[AC-019] [AC-020] [AC-021] tags each item with exactly one source tag", async () => {
    const data = body("desc");
    data.items = [
      { ...item("a", "2024-05-21", "Orthopedic visit", null), sourceTag: "Record" },
      { ...item("b", "2023-03-14", "Knee X-ray claim", null), sourceTag: "Insurance claim" },
    ];
    vi.mocked(api.GET).mockResolvedValue(apiOk(data) as never);
    renderIt();
    await screen.findByText("Orthopedic visit");
    const rows = screen.getAllByRole("listitem");
    expect(rows).toHaveLength(2);
    expect(rows[0].textContent).toContain("Record");
    expect(rows[0].textContent).not.toContain("Insurance claim");
    expect(rows[1].textContent).toContain("Insurance claim");
    expect(screen.getAllByText(/^(Record|Insurance claim)$/)).toHaveLength(2);
  });

  it("[AC-024] asks for the focused entry, scrolls to it and highlights it", async () => {
    const scroll = vi.fn();
    Element.prototype.scrollIntoView = scroll;
    const b = body("desc");
    b.items[1] = { ...b.items[1], focused: true };
    vi.mocked(api.GET).mockResolvedValue(apiOk(b) as never);
    render(
      <MemoryRouter initialEntries={["/timeline?patient=synth-hero-01&focus=b"]}>
        <Timeline />
      </MemoryRouter>,
    );
    const li = (await screen.findByText("Lab result")).closest("li");
    expect(li?.getAttribute("aria-current")).toBe("true");
    expect(JSON.stringify(vi.mocked(api.GET).mock.calls[0][1])).toContain('"focus":"b"');
    expect(scroll).toHaveBeenCalled();
  });

  it("[AC-025] shows the focused entry's date and source tag", async () => {
    const b = body("desc");
    b.items[0] = { ...b.items[0], focused: true };
    vi.mocked(api.GET).mockResolvedValue(apiOk(b) as never);
    renderIt();
    const li = (await screen.findByText("Orthopedic visit")).closest("li");
    expect(li?.textContent).toContain("2024-05-21");
    expect(li?.textContent).toContain("Record");
  });

  it("[AC-016] shows the server's error", async () => {
    vi.mocked(api.GET).mockResolvedValue(
      apiError({ detail: "A patient can open only their own timeline." }) as never,
    );
    renderIt();
    expect(await screen.findByText("A patient can open only their own timeline.")).toBeTruthy();
  });
});
