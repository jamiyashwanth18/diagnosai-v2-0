import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it } from "vitest";

import Case from "./Case";

function renderIt() {
  return render(
    <MemoryRouter>
      <Case />
    </MemoryRouter>,
  );
}

describe("Case summary", () => {
  it("[AC-026] shows the ASAS-style criterion as met and cites its data", async () => {
    renderIt();
    expect(await screen.findByText(/Cites: Back pain since age 22/)).toBeTruthy();
    expect(screen.getByText("ASAS-style referral")).toBeTruthy();
  });

  it("[AC-031] shows the tier next to its reasons on the clinician screen only", async () => {
    renderIt();
    expect(await screen.findByText("High")).toBeTruthy();
    expect(screen.getAllByText(/Back pain since age 22/).length).toBeGreaterThan(0);
    expect(screen.getByText(/visible on clinician screens only/)).toBeTruthy();
  });

  it("[AC-027] shows the SPARTAN points total and the threshold of 3", async () => {
    renderIt();
    expect(await screen.findByText(/SPARTAN-style points: 7 of 8/)).toBeTruthy();
    expect(screen.getByText(/The referral threshold is 3 points/)).toBeTruthy();
  });
});
