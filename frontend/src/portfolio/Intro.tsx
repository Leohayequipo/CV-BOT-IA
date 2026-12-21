import { Photo } from '../components/ui/Avatar';
import { Card } from '../components/ui/Card';
import { CoverGraph } from '../features/profile/CoverGraph';
import { EuBadge } from '../features/profile/EuBadge';
import { localize, profile } from '../features/profile/profile';
import { useI18n } from '../i18n/useI18n';
import { ContactLinks } from './ContactLinks';

/** Who he is, in one screen. The cover lights up while the assistant thinks (ADR-020). */
export function Intro({ activeNode }: { activeNode: string | null }) {
  const { messages, locale } = useI18n();
  const { basics, summary } = profile;
  return (
    <Card aria-labelledby="name" className="overflow-hidden">
      <CoverGraph activeNode={activeNode} />
      <div className="px-4 pb-5 md:px-6 md:pb-6">
        <Photo
          alt={localize(basics.photo.alt, locale)}
          className="relative -mt-12 size-28 border-3 border-card"
        />
        <h1 id="name" className="mt-3 text-display font-semibold">
          {basics.name}
        </h1>
        <p className="mt-1 text-title">{localize(basics.headline, locale)}</p>
        <p className="mt-1 text-muted">{localize(basics.focus, locale)}</p>
        <div className="mt-3 flex flex-wrap items-center gap-x-3 gap-y-2">
          <EuBadge label={messages.profile.euBadge} className="px-2.5 py-1 text-label" />
          <span className="text-small text-muted">{localize(basics.location, locale)}</span>
        </div>
        <div className="mt-4 flex max-w-[68ch] flex-col gap-2.5 text-answer">
          {localize(summary, locale)
            .split('\n')
            .filter(Boolean)
            .map((paragraph) => (
              <p key={paragraph}>{paragraph}</p>
            ))}
        </div>
        <div className="mt-5">
          <ContactLinks />
        </div>
      </div>
    </Card>
  );
}
