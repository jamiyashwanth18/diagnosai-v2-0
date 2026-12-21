import type { SlotTheme } from "./types";

export const slotTheme: SlotTheme = {
  AuthForm: {
    error: "text-[13px] text-red-600",
    field: "flex flex-col gap-2",
    form: "flex flex-col gap-4",
    input:
      "h-12 px-4 rounded-[var(--brand-radius)] border border-[var(--brand-border)] bg-[var(--brand-bg)] text-[15px] text-[var(--brand-fg)] placeholder:text-[var(--brand-fg-muted)] transition-colors duration-[180ms] hover:border-[var(--brand-primary)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--brand-primary)]",
    label: "text-[13px] text-[var(--brand-fg-muted)]",
    link: "text-[13px] text-[var(--brand-fg)] underline transition-colors duration-[180ms] hover:text-[var(--brand-fg-muted)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--brand-primary)] rounded-full",
    notice: "text-[13px] text-[var(--brand-fg-muted)]",
    root: "w-full max-w-[440px] mx-auto bg-[var(--brand-surface)] border border-[var(--brand-border)] rounded-[var(--brand-radius)] p-10 font-[family-name:var(--brand-font-body)] text-[var(--brand-fg)]",
    sso: "flex flex-col gap-2 pt-4",
    ssoButton:
      "h-12 px-6 rounded-full border border-[var(--brand-border)] bg-[var(--brand-bg)] text-[15px] text-[var(--brand-fg)] transition-colors duration-[180ms] hover:bg-[var(--brand-hover)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--brand-primary)]",
    submit:
      "h-12 px-6 rounded-full bg-[var(--brand-primary)] text-[var(--brand-bg)] text-[15px] font-medium transition-colors duration-[180ms] hover:bg-[var(--brand-accent)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2 focus-visible:ring-[var(--brand-primary)] disabled:opacity-50",
    title:
      "text-[28px] font-semibold font-[family-name:var(--brand-font-heading)] text-[var(--brand-fg)] pb-4",
  },
  DataForm: {
    actions: "flex flex-wrap items-center justify-end gap-2 pt-2",
    checkbox:
      "h-5 w-5 rounded-full border border-[var(--brand-border)] accent-[var(--brand-primary)] cursor-pointer transition-colors duration-[180ms] hover:border-[var(--brand-primary)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--brand-primary)]",
    error: "text-[13px] text-red-600",
    field: "flex flex-col gap-2",
    input:
      "h-12 px-4 rounded-[var(--brand-radius)] border border-[var(--brand-border)] bg-[var(--brand-bg)] text-[15px] text-[var(--brand-fg)] placeholder:text-[var(--brand-fg-muted)] transition-colors duration-[180ms] hover:border-[var(--brand-primary)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--brand-primary)]",
    label: "text-[13px] text-[var(--brand-fg-muted)]",
    notice: "text-[13px] text-[var(--brand-fg-muted)]",
    root: "w-full max-w-[720px] mx-auto bg-[var(--brand-surface)] border border-[var(--brand-border)] rounded-[var(--brand-radius)] p-10 flex flex-col gap-6 font-[family-name:var(--brand-font-body)] text-[15px] text-[var(--brand-fg)]",
    select:
      "h-12 px-4 rounded-[var(--brand-radius)] border border-[var(--brand-border)] bg-[var(--brand-bg)] text-[15px] text-[var(--brand-fg)] transition-colors duration-[180ms] hover:border-[var(--brand-primary)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--brand-primary)]",
    submit:
      "h-12 px-6 rounded-full bg-[var(--brand-primary)] text-[var(--brand-bg)] text-[15px] font-medium transition-colors duration-[180ms] hover:bg-[var(--brand-accent)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2 focus-visible:ring-[var(--brand-primary)] disabled:opacity-50",
    textarea:
      "min-h-[120px] px-4 py-3 rounded-[var(--brand-radius)] border border-[var(--brand-border)] bg-[var(--brand-bg)] text-[15px] text-[var(--brand-fg)] placeholder:text-[var(--brand-fg-muted)] transition-colors duration-[180ms] hover:border-[var(--brand-primary)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--brand-primary)]",
  },
  DataList: {
    action:
      "h-10 px-4 rounded-full border border-[var(--brand-border)] bg-[var(--brand-bg)] text-[13px] text-[var(--brand-fg)] transition-colors duration-[180ms] hover:bg-[var(--brand-primary)] hover:text-[var(--brand-bg)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--brand-primary)]",
    badge:
      "inline-flex items-center self-start px-3 py-1 rounded-full bg-[var(--brand-primary)] text-[var(--brand-bg)] text-[13px]",
    empty: "p-10 text-center text-[15px] text-[var(--brand-fg-muted)]",
    error: "p-4 text-[15px] text-red-600",
    image:
      "w-full aspect-[4/3] object-cover rounded-[var(--brand-radius)] bg-[var(--brand-border)]",
    item: "flex flex-col gap-2 p-6 bg-[var(--brand-surface)] border border-[var(--brand-border)] rounded-[var(--brand-radius)] transition-colors duration-[180ms] hover:bg-[var(--brand-hover)] hover:border-[var(--brand-primary)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--brand-primary)]",
    itemMeta: "text-[13px] text-[var(--brand-fg-muted)]",
    itemSubtitle: "text-[15px] text-[var(--brand-fg-muted)]",
    itemTitle:
      "text-[24px] font-semibold font-[family-name:var(--brand-font-heading)] text-[var(--brand-fg)]",
    list: "grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6",
    root: "w-full max-w-[1440px] mx-auto flex flex-col gap-4 font-[family-name:var(--brand-font-body)] text-[15px] text-[var(--brand-fg)] bg-[var(--brand-bg)]",
    search:
      "h-12 px-4 rounded-[var(--brand-radius)] border border-[var(--brand-border)] bg-[var(--brand-surface)] text-[15px] text-[var(--brand-fg)] placeholder:text-[var(--brand-fg-muted)] transition-colors duration-[180ms] hover:border-[var(--brand-primary)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--brand-primary)]",
    skeleton:
      "h-40 rounded-[var(--brand-radius)] bg-[var(--brand-border)] animate-pulse motion-reduce:animate-none",
  },
  DataTable: {
    cell: "px-4 py-3 text-[15px] text-[var(--brand-fg)]",
    empty: "p-10 text-center text-[15px] text-[var(--brand-fg-muted)]",
    error: "p-4 text-[15px] text-red-600",
    filter:
      "h-10 px-4 rounded-full border border-[var(--brand-border)] bg-[var(--brand-surface)] text-[13px] text-[var(--brand-fg)] transition-colors duration-[180ms] hover:bg-[var(--brand-hover)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--brand-primary)]",
    head: "border-b border-[var(--brand-border)]",
    headCell:
      "px-4 py-3 text-[13px] font-medium text-[var(--brand-fg-muted)] font-[family-name:var(--brand-font-heading)]",
    pageButton:
      "h-10 min-w-10 px-4 rounded-full border border-[var(--brand-border)] bg-[var(--brand-surface)] text-[13px] text-[var(--brand-fg)] transition-colors duration-[180ms] hover:bg-[var(--brand-primary)] hover:text-[var(--brand-bg)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--brand-primary)] disabled:opacity-50",
    pagination:
      "flex items-center justify-between gap-2 pt-4 text-[13px] text-[var(--brand-fg-muted)]",
    root: "w-full max-w-[1440px] mx-auto bg-[var(--brand-bg)] text-[var(--brand-fg)] font-[family-name:var(--brand-font-body)] text-[15px] border border-[var(--brand-border)] rounded-[var(--brand-radius)] p-6",
    row: "border-b border-[var(--brand-border)] transition-colors duration-[180ms] hover:bg-[var(--brand-hover)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--brand-primary)]",
    search:
      "h-10 px-4 rounded-[var(--brand-radius)] border border-[var(--brand-border)] bg-[var(--brand-surface)] text-[15px] text-[var(--brand-fg)] placeholder:text-[var(--brand-fg-muted)] transition-colors duration-[180ms] hover:border-[var(--brand-primary)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--brand-primary)]",
    skeleton: "h-4 rounded-full bg-[var(--brand-border)] animate-pulse motion-reduce:animate-none",
    table: "w-full border-collapse text-left text-[15px]",
    toolbar: "flex flex-wrap items-center justify-between gap-4 pb-4",
  },
};
