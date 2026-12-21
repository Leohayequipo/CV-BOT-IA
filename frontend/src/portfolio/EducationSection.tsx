import { localize, profile } from '../features/profile/profile';
import { useI18n } from '../i18n/useI18n';
import { Section } from './Section';

export function EducationSection() {
  const { messages, locale } = useI18n();
  return (
    <Section id="education" title={messages.portfolio.education}>
      <ul className="flex flex-col gap-4">
        {profile.education.map((entry) => (
          <li key={entry.degree.en}>
            <h3 className="text-card-title font-semibold">{localize(entry.degree, locale)}</h3>
            <p className="text-small text-muted">
              {entry.institution} · {entry.year}
            </p>
            {entry.note && <p className="mt-1.5">{localize(entry.note, locale)}</p>}
          </li>
        ))}
      </ul>
      <h3 className="mt-5 mb-1 text-card-title font-semibold">{messages.portfolio.languages}</h3>
      <ul>
        {profile.languages.map((language) => (
          <li key={language.name.en}>
            {localize(language.name, locale)}:{' '}
            <span className="text-muted">{localize(language.level, locale)}</span>
          </li>
        ))}
      </ul>
    </Section>
  );
}
