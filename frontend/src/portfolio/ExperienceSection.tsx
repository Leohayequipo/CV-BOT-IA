import { InitialsTile } from '../components/ui/InitialsTile';
import { Pill } from '../components/ui/Pill';
import { localize, profile } from '../features/profile/profile';
import { useI18n } from '../i18n/useI18n';
import { AskButton } from './AskButton';
import { Section } from './Section';

type Company = (typeof profile.experience)[number];
type Role = Company['roles'][number];

/** Every company and role, in the profile's order: by relevance, as in his CV. */
export function ExperienceSection({ onAsk }: { onAsk: (question: string) => void }) {
  const { messages, locale } = useI18n();
  const { nav, portfolio } = messages;
  return (
    <Section id="experience" title={nav.experience}>
      <ul className="flex flex-col gap-6">
        {profile.experience.map((company) => {
          const name = company.short_name ?? company.company;
          const details = [
            company.description && localize(company.description, locale),
            company.formerly && portfolio.formerly(company.formerly),
            company.location && localize(company.location, locale),
          ].filter(Boolean);
          return (
            <li
              key={company.id}
              className="flex gap-3 border-t border-border pt-6 first:border-t-0 first:pt-0"
            >
              <InitialsTile initials={company.initials} size="md" />
              <div className="min-w-0 flex-1">
                <div className="flex flex-wrap items-start justify-between gap-x-3 gap-y-2">
                  <div className="min-w-0">
                    <h3 className="text-heading font-semibold">{company.company}</h3>
                    {details.length > 0 && (
                      <p className="text-small text-muted">{details.join(' · ')}</p>
                    )}
                  </div>
                  <AskButton about={name} onClick={() => onAsk(portfolio.askCompany(name))} />
                </div>
                <ul className="mt-3 flex flex-col gap-5">
                  {company.roles.map((role) => (
                    <RoleItem key={role.start} role={role} />
                  ))}
                </ul>
              </div>
            </li>
          );
        })}
      </ul>
    </Section>
  );
}

function RoleItem({ role }: { role: Role }) {
  const { messages, locale } = useI18n();
  // Keyed by the profile's work_mode values: remote, hybrid, onsite
  const workModes: Partial<Record<string, string>> = messages.workModes;
  return (
    <li>
      <h4 className="text-card-title font-semibold">{localize(role.title, locale)}</h4>
      <p className="text-small text-muted">
        {localize(role.period, locale)}
        {role.work_mode && ` · ${workModes[role.work_mode] ?? role.work_mode}`}
      </p>
      <ul className="mt-2 flex list-disc flex-col gap-1.5 pl-4 marker:text-muted">
        {role.highlights.map((highlight) => (
          <li key={highlight.en}>{localize(highlight, locale)}</li>
        ))}
      </ul>
      {role.stack && role.stack.length > 0 && (
        <ul className="mt-2.5 flex flex-wrap gap-1.5">
          {role.stack.map((technology) => (
            <Pill key={technology}>{technology}</Pill>
          ))}
        </ul>
      )}
    </li>
  );
}
