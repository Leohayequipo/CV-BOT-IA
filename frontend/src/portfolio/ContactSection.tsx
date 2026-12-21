import { ExternalLink } from '../components/ui/ExternalLink';
import { REPO_URL } from '../config';
import { localize, profile } from '../features/profile/profile';
import { useI18n } from '../i18n/useI18n';
import { ContactLinks } from './ContactLinks';
import { Section } from './Section';

export function ContactSection() {
  const { messages, locale } = useI18n();
  const { basics } = profile;
  return (
    <>
      <Section id="contact" title={messages.nav.contact}>
        <p>{localize(basics.work_preference, locale)}.</p>
        <p className="mt-1 mb-4 text-muted">{localize(basics.work_authorization, locale)}.</p>
        <ContactLinks />
      </Section>
      <p className="text-center text-label text-muted">
        {messages.shortcuts.openSource} ·{' '}
        <ExternalLink href={REPO_URL} className="text-accent hover:text-text">
          {messages.shortcuts.seeHowItsBuilt}
        </ExternalLink>
      </p>
    </>
  );
}
