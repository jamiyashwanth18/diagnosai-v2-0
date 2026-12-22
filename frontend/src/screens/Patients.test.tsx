import { render, screen, within } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it } from "vitest";

import Patients from "./Patients";

function renderIt() {
  return render(
    <MemoryRouter>
      <Patients />
    </MemoryRouter>,
  );
}

function rowOf(name: string) {
  return screen.getByRole("heading", { name, level: 2 }).closest("li") as HTMLElement;
}

describe("Clinician patient list", () => {
  it("[AC-029] shows Marcus as High", () => {
    renderIt();
    expect(rowOf("Marcus").querySelector("[data-tier]")?.getAttribute("data-tier")).toBe("High");
  });

  it("[AC-030] shows Priya as Moderate or High", () => {
    renderIt();
    const tier = rowOf("Priya").querySelector("[data-tier]")?.getAttribute("data-tier");
    expect(["Moderate", "High"]).toContain(tier);
  });

  it("[AC-031] shows each tier next to its reasons", () => {
    renderIt();
    const row = rowOf("Marcus");
    expect(
      within(row).getByText(/inflammatory pattern, HLA-B27 positive and uveitis/),
    ).toBeTruthy();
    expect(screen.getByText(/Every tier sits next to the reasons behind it/)).toBeTruthy();
  });
});
