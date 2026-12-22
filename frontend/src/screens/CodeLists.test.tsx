import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { api } from "@/api/client";
import { apiError, apiOk } from "@/api/test-responses";

import CodeLists from "./CodeLists";

vi.mock("@/api/client", () => ({ api: { GET: vi.fn() } }));

const body = {
  pack: "axspa",
  version: "1",
  reviewStatus: "pending clinical review",
  codeLists: [
    {
      key: "back_pain",
      system: "ICD-10",
      reviewStatus: "pending clinical review",
      codes: ["M54.50"],
      textTerms: ["back pain"],
    },
    {
      key: "crp",
      system: "LOINC",
      reviewStatus: "pending clinical review",
      codes: ["1988-5"],
      textTerms: [],
    },
  ],
};

function renderIt() {
  return render(
    <MemoryRouter>
      <CodeLists />
    </MemoryRouter>,
  );
}

describe("CodeLists", () => {
  beforeEach(() => vi.mocked(api.GET).mockReset());

  it("[AC-061] labels every code list pending clinical review", async () => {
    vi.mocked(api.GET).mockResolvedValue(apiOk(body) as never);
    renderIt();
    expect(await screen.findByText("M54.50")).toBeTruthy();
    expect(screen.getByText("1988-5")).toBeTruthy();
    expect(screen.getAllByText("pending clinical review")).toHaveLength(2);
  });

  it("[AC-062] reads the lists from the API", async () => {
    vi.mocked(api.GET).mockResolvedValue(apiOk(body) as never);
    renderIt();
    expect(await screen.findByText("back_pain")).toBeTruthy();
    expect(vi.mocked(api.GET).mock.calls[0][0]).toBe("/clinician/condition-packs/axspa/code-lists");
  });

  it("[AC-061] shows the server's error message", async () => {
    vi.mocked(api.GET).mockResolvedValue(apiError({ detail: "Clinicians only" }) as never);
    renderIt();
    expect(await screen.findByText("Clinicians only")).toBeTruthy();
  });
});
