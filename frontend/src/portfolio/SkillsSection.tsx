import { Pill } from '../components/ui/Pill';
import { localize, profile } from '../features/profile/profile';
import { useI18n } from '../i18n/useI18n';
import { Section } from './Section';

/** The whole stack; the card in the chat shows only the main part of it. */
export function SkillsSection() {
  const { messages, locale } = useI18n();
  return (
    <Section id="skills" title={messages.nav.skills}>
      <div className="grid gap-x-6 gap-y-5 sm:grid-cols-2">
        {profile.skills.map((group) => (
          <div key={group.id}>
            <h3 className="mb-1.5 text-label font-semibold text-muted">
              {localize(group.label, locale)}
            </h3>
            <ul className="flex flex-wrap gap-1.5">
              {group.items.map((item) => {
                const skill = localize(item, locale);
                return <Pill key={skill}>{skill}</Pill>;
              })}
            </ul>
          </div>
        ))}
      </div>
    </Section>
  );
}
