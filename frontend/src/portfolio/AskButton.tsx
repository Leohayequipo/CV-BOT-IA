import { Sparkles } from 'lucide-react';
import { useI18n } from '../i18n/useI18n';

type AskButtonProps = {
  // What it asks about, for screen readers: the page has many of these buttons
  about: string;
  onClick: () => void;
};

/** Sends a question about the item next to it to the assistant. */
export function AskButton({ about, onClick }: AskButtonProps) {
  const { messages } = useI18n();
  const label = messages.portfolio.askAbout;
  return (
    <button
      type="button"
      // Starts with the visible label, so voice control users can say it (WCAG 2.5.3)
      aria-label={`${label}: ${about}`}
      onClick={onClick}
      className="inline-flex min-h-9 shrink-0 items-center gap-1.5 rounded-full border border-accent px-3.5 text-small font-semibold text-accent hover:bg-accent-soft"
    >
      <Sparkles size={14} aria-hidden="true" />
      {label}
    </button>
  );
}
