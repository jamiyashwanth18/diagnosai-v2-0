export default function SyntheticNotice() {
  return (
    <div
      role="note"
      className="border-b px-4 py-2 text-center text-xs font-medium"
      style={{ backgroundColor: "var(--brand-surface)", borderColor: "var(--brand-border)" }}
    >
      {"All data in this app is synthetic. No real patient data or PHI is held."}
    </div>
  );
}
