import { Download } from 'lucide-react';
import { LanguageSwitch } from '../app/LanguageSwitch';
import { cvUrl } from '../config';
import { profile } from '../features/profile/profile';
import { ThemeToggle } from '../features/theme/ThemeToggle';
import type { Theme } from '../features/theme/useTheme';
import { useI18n } from '../i18n/useI18n';

type PortfolioHeaderProps = {
  theme: Theme;
  onToggleTheme: () => void;
};

/** Stays at the top while the CV scrolls. On a phone, the section links give way to the rest. */
export function PortfolioHeader({ theme, onToggleTheme }: PortfolioHeaderProps) {
  const { messages } = useI18n();
  const { nav, site, portfolio } = messages;
  const cv = cvUrl();
  const sections = [
    { id: 'experience', label: nav.experience },
    { id: 'projects', label: nav.projects },
    { id: 'skills', label: nav.skills },
    { id: 'education', label: portfolio.education },
    { id: 'contact', label: nav.contact },
  ];
  return (
    <header className="sticky top-0 z-10 border-b border-border bg-card">
      <div className="mx-auto flex h-14 max-w-[1160px] items-center gap-2 px-3.5 md:px-4">
        <a href="#top" className="flex min-w-0 items-center gap-2.5 text-text">
          <span
            aria-hidden="true"
            className="flex size-[34px] shrink-0 items-center justify-center rounded-tile bg-accent font-bold tracking-[0.5px] text-accent-ink"
          >
            {site.monogram}
          </span>
          <span className="truncate text-card-title font-semibold">{profile.basics.name}</span>
        </a>
        <nav aria-label={nav.label} className="ml-auto hidden md:flex">
          {sections.map((section) => (
            <a
              key={section.id}
              href={`#${section.id}`}
              className="flex h-10 items-center rounded-chip px-2.5 text-small font-semibold text-muted hover:bg-subtle hover:text-text"
            >
              {section.label}
            </a>
          ))}
        </nav>
        <div className="ml-auto flex shrink-0 items-center gap-1.5 md:ml-2">
          <LanguageSwitch />
          <ThemeToggle theme={theme} onToggle={onToggleTheme} size="md" />
          {cv && (
            <a
              href={cv}
              aria-label={site.downloadCv}
              title={site.downloadCv}
              className="flex size-10 items-center justify-center rounded-full bg-accent text-accent-ink hover:brightness-108"
            >
              <Download size={18} aria-hidden="true" />
            </a>
          )}
        </div>
      </div>
    </header>
  );
}
