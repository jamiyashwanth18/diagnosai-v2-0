import { fireEvent, render, screen, within } from "@testing-library/react";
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

  it("[AC-035] names osteitis condensans ilii for Hannah and keeps her out of High", async () => {
    renderIt();
    fireEvent.click(await screen.findByRole("button", { name: /Hannah/ }));
    expect(await screen.findByText("Moderate")).toBeTruthy();
    expect(
      screen.getAllByText("Pattern consistent with osteitis condensans ilii").length,
    ).toBeGreaterThan(0);
    expect(screen.queryByText("High")).toBeNull();
  });

  it("[AC-036] lists Dana's lab and NSAID counter-evidence", async () => {
    renderIt();
    fireEvent.click(await screen.findByRole("button", { name: /Dana/ }));
    expect((await screen.findAllByText("No relief from two NSAID courses")).length).toBeGreaterThan(
      0,
    );
    expect(screen.getAllByText("CRP and ESR both normal").length).toBeGreaterThan(0);
    expect(screen.queryByText("High")).toBeNull();
  });

  it("[AC-037] gives each counter-evidence item a source link", async () => {
    renderIt();
    fireEvent.click(await screen.findByRole("button", { name: /Dana/ }));
    expect(
      (
        await screen.findAllByRole("button", {
          name: "View source for No relief from two NSAID courses in the timeline",
        })
      ).length,
    ).toBeGreaterThan(0);
    expect(
      screen.getAllByRole("button", {
        name: "View source for CRP and ESR both normal in the timeline",
      }).length,
    ).toBeGreaterThan(0);
  });

  it("[AC-033] lists what we need, with the intake and older records, for Insufficient history", async () => {
    renderIt();
    fireEvent.click(screen.getByRole("button", { name: "Luis" }));
    expect((await screen.findAllByText("What we need")).length).toBeGreaterThan(0);
    expect(screen.getByText(/Patient intake with back pain onset/)).toBeTruthy();
    expect(screen.getByText(/Records from before March 2026/)).toBeTruthy();
  });

  it("[AC-038] cites uveitis among Maya's top evidence", async () => {
    renderIt();
    fireEvent.click(await screen.findByRole("button", { name: /Maya/ }));
    const top = (await screen.findByText("Top evidence, ranked")).closest("section") as HTMLElement;
    expect(within(top).getByText("Anterior uveitis, second episode")).toBeTruthy();
    expect(within(top).getByText("Anterior uveitis, first episode")).toBeTruthy();
  });

  it("[AC-039] shows Maya's patient-reported stiffness with its own source label", async () => {
    renderIt();
    fireEvent.click(await screen.findByRole("button", { name: /Maya/ }));
    const top = (await screen.findByText("Top evidence, ranked")).closest("section") as HTMLElement;
    expect(within(top).getByText("Morning back stiffness for four years")).toBeTruthy();
    expect(within(top).getAllByText("Pre-loaded intake answers").length).toBeGreaterThan(0);
    expect(within(top).getAllByText("You told us").length).toBeGreaterThan(0);
  });

  it("[AC-027] shows the SPARTAN points total and the threshold of 3", async () => {
    renderIt();
    expect(await screen.findByText(/SPARTAN-style points: 7 of 8/)).toBeTruthy();
    expect(screen.getByText(/The referral threshold is 3 points/)).toBeTruthy();
  });
});
