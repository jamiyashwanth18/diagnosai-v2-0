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

  it("[AC-032] shows Luis as Insufficient history and never as Low", () => {
    renderIt();
    const chip = rowOf("Luis").querySelector("[data-tier]") as HTMLElement;
    expect(chip.getAttribute("data-tier")).toBe("Insufficient history");
    expect(within(rowOf("Luis")).queryByText("Low")).toBeNull();
  });

  it("[AC-034] styles Insufficient history differently from Low", () => {
    renderIt();
    const insufficient = rowOf("Luis").querySelector("[data-tier]") as HTMLElement;
    const low = document.querySelector('[data-tier="Low"]') as HTMLElement;
    expect(insufficient.textContent).not.toBe(low.textContent);
    expect(insufficient.style.border).not.toBe(low.style.border);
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
