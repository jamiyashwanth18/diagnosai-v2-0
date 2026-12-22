import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { api } from "@/api/client";
import { apiError, apiOk } from "@/api/test-responses";

import Case from "./Case";

vi.mock("@/api/client", () => ({ api: { GET: vi.fn() } }));

const ev = (label: string) => ({ label, source: "Lab result", date: "2025-02-11" });

const body = (tier: string) => ({
  tierBlock: { tier, reason: "Back pain with HLA-B27. Consider axSpA." },
  patientId: "synth-hero-01",
  patientName: "Marcus",
  topEvidence: [ev("HLA-B27 positive")],
  evidenceFor: [ev("Sacroiliitis on MRI")],
  evidenceAgainst: [ev("CRP normal")],
  conflictingLabels: [
    {
      label: "Back pain vs strain",
      date: "2024-05-01",
      source: "Primary care note",
      explanation: "A strain does not explain night pain.",
    },
  ],
  summaryNotes: ["A negative HLA-B27 and a normal CRP do not rule out axSpA."],
  criteria: [
    {
      criterionKey: "A1",
      label: "Back pain 3+ months",
      met: true,
      status: "met",
      cited: [{ label: "PCP note", timelineItemId: "t1" }],
    },
    { criterionKey: "A2", label: "Age under 45", met: false, status: "not_met", cited: [] },
    { criterionKey: "A3", label: "HLA-B27", met: false, status: "missing_data", cited: [] },
  ],
  suggestedWorkup: [{ text: "Repeat CRP", reason: "Check inflammation" }],
  whatWeNeed: [],
  disclaimer: "Decision support only.",
});

function renderIt() {
  return render(
    <MemoryRouter initialEntries={["/case?patient=synth-hero-01"]}>
      <Case />
    </MemoryRouter>,
  );
}

describe("Case summary", () => {
  beforeEach(() => vi.mocked(api.GET).mockReset());

  it("[AC-040] shows every section of the one-page case", async () => {
    vi.mocked(api.GET).mockResolvedValue(apiOk(body("High")));
    renderIt();
    expect(await screen.findByText(/HLA-B27 positive/)).toBeTruthy();
    expect(screen.getByText(/Sacroiliitis on MRI/)).toBeTruthy();
    expect(screen.getByText(/CRP normal/)).toBeTruthy();
    expect(screen.getByText(/Back pain vs strain/)).toBeTruthy();
    expect(screen.getByText(/Back pain 3\+ months: Met/)).toBeTruthy();
    expect(screen.getByText(/Repeat CRP/)).toBeTruthy();
  });

  it("[AC-047] lists each conflicting label with date, source and explanation", async () => {
    vi.mocked(api.GET).mockResolvedValue(apiOk(body("High")));
    renderIt();
    expect(await screen.findByText(/Back pain vs strain \(2024-05-01\)/)).toBeTruthy();
    expect(screen.getByText("Source: Primary care note")).toBeTruthy();
    expect(screen.getByText("A strain does not explain night pain.")).toBeTruthy();
  });

  it("[AC-049] states negative HLA-B27 and normal CRP do not rule out axSpA", async () => {
    vi.mocked(api.GET).mockResolvedValue(apiOk(body("High")));
    renderIt();
    expect(await screen.findByText(/do not rule out axSpA/)).toBeTruthy();
  });

  it("[AC-050] marks met with a source link and not met plainly", async () => {
    vi.mocked(api.GET).mockResolvedValue(apiOk(body("High")));
    renderIt();
    const link = await screen.findByRole("link", { name: /PCP note/ });
    expect(link.getAttribute("href")).toBe("/timeline?patient=synth-hero-01&focus=t1");
    expect(screen.getByText(/Age under 45: Not met/)).toBeTruthy();
  });

  it("[AC-051] marks unreachable data as missing data, not not met", async () => {
    vi.mocked(api.GET).mockResolvedValue(apiOk(body("High")));
    renderIt();
    expect(await screen.findByText(/HLA-B27: Missing data/)).toBeTruthy();
    expect(screen.queryByText(/HLA-B27: Not met/)).toBeNull();
  });

  it("[AC-040] shows Insufficient history as the tier", async () => {
    vi.mocked(api.GET).mockResolvedValue(apiOk(body("Insufficient history")));
    renderIt();
    expect(await screen.findByText("Insufficient history")).toBeTruthy();
  });

  it("[AC-041] puts the tier and reason in the first block", async () => {
    vi.mocked(api.GET).mockResolvedValue(apiOk(body("High")));
    renderIt();
    const block = await screen.findByLabelText("Risk tier");
    expect(block.textContent).toContain("High");
    expect(block.textContent).toContain("Consider axSpA");
    expect(
      block.compareDocumentPosition(screen.getByRole("heading", { name: "Top evidence" })) &
        Node.DOCUMENT_POSITION_FOLLOWING,
    ).toBeTruthy();
  });

  it("[AC-042] shows five ranked items with date, source tag and a source link", async () => {
    const six = Array.from({ length: 6 }, (_, i) => ({
      ...ev(`Item ${i + 1}`),
      timelineItemId: `t${i + 1}`,
    }));
    vi.mocked(api.GET).mockResolvedValue(apiOk({ ...body("High"), topEvidence: six }));
    renderIt();
    const list = await screen.findByTestId("top-evidence");
    expect(list.querySelectorAll("li").length).toBe(5);
    expect(list.textContent).toContain("2025-02-11");
    expect(list.textContent).toContain("Lab result");
  });

  it("[AC-043] shows only the items that exist", async () => {
    vi.mocked(api.GET).mockResolvedValue(apiOk(body("High")));
    renderIt();
    const list = await screen.findByTestId("top-evidence");
    expect(list.querySelectorAll("li").length).toBe(1);
  });

  it("[AC-044] links each item to its source", async () => {
    vi.mocked(api.GET).mockResolvedValue(
      apiOk({ ...body("High"), topEvidence: [{ ...ev("MRI"), timelineItemId: "t9" }] }),
    );
    renderIt();
    const link = await screen.findByRole("link", { name: "View source" });
    expect(link.getAttribute("href")).toBe("/timeline?patient=synth-hero-01&focus=t9");
  });

  it("[AC-045] shows evidence for and against", async () => {
    vi.mocked(api.GET).mockResolvedValue(apiOk(body("High")));
    renderIt();
    expect(await screen.findByRole("heading", { name: "Evidence for" })).toBeTruthy();
    expect(screen.getByRole("heading", { name: "Evidence against" })).toBeTruthy();
    expect(screen.getByText(/CRP normal/)).toBeTruthy();
  });

  it("[AC-046] says none was found when there is no evidence against", async () => {
    vi.mocked(api.GET).mockResolvedValue(apiOk({ ...body("High"), evidenceAgainst: [] }));
    renderIt();
    expect(await screen.findByText("None was found.")).toBeTruthy();
  });

  it("[AC-052] shows each workup item with its reason and evidence", async () => {
    const b = body("High");
    b.suggestedWorkup = [{ text: "HLA-B27 test", reason: "Back pain for months" }];
    vi.mocked(api.GET).mockResolvedValue(apiOk(b));
    renderIt();
    expect(await screen.findByText("Consider: HLA-B27 test")).toBeTruthy();
    expect(screen.getByText("Why: Back pain for months")).toBeTruthy();
  });

  it("[AC-053] words the workup as a suggestion with no action buttons", async () => {
    vi.mocked(api.GET).mockResolvedValue(apiOk(body("High")));
    renderIt();
    expect(await screen.findByText(/You decide the next steps/)).toBeTruthy();
    const names = screen.getAllByRole("button").map((x) => x.textContent);
    expect(names).toEqual(["Back to patient list"]);
  });

  it("[AC-054] shows rheumatology review of imaging for Hannah", async () => {
    const b = body("Moderate");
    b.suggestedWorkup = [{ text: "Rheumatology review of imaging", reason: "MRI is unclear" }];
    vi.mocked(api.GET).mockResolvedValue(apiOk(b));
    renderIt();
    expect(await screen.findByText(/Rheumatology review of imaging/)).toBeTruthy();
    expect(screen.queryByText(/biologic/i)).toBeNull();
  });

  it("[AC-063] offers no button or link to order, schedule, bill or prescribe", async () => {
    vi.mocked(api.GET).mockResolvedValue(
      apiOk({ ...body("High"), topEvidence: [{ ...ev("MRI"), timelineItemId: "t9" }] }),
    );
    renderIt();
    await screen.findByText(/Repeat CRP/);
    const actions = [...screen.queryAllByRole("button"), ...screen.queryAllByRole("link")];
    expect(actions.length).toBeGreaterThan(0);
    for (const a of actions) {
      expect(a.textContent).not.toMatch(/order|schedul|book|bill|prescrib/i);
    }
  });

  it("[AC-064] words the output as decision support and never says the patient has axSpA", async () => {
    vi.mocked(api.GET).mockResolvedValue(apiOk(body("High")));
    renderIt();
    await screen.findByText(/Repeat CRP/);
    const text = document.body.textContent ?? "";
    expect(text).toContain("Consider axSpA");
    expect(text).toContain("Decision support only.");
    expect(text).not.toMatch(/(patient|he|she|they) (has|have|is diagnosed with) axSpA/i);
    expect(text).not.toMatch(/diagnosed with axSpA|has axSpA/i);
  });

  it("[AC-040] shows the server's error", async () => {
    vi.mocked(api.GET).mockResolvedValue(
      apiError({ detail: "Only clinicians can read the case." }, 403),
    );
    renderIt();
    expect(await screen.findByText("Only clinicians can read the case.")).toBeTruthy();
  });
});
