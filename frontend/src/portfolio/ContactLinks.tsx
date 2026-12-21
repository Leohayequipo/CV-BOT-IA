import { MessageCircle } from 'lucide-react';
import { ExternalLink } from '../components/ui/ExternalLink';
import { whatsappUrl } from '../config';
import { profile } from '../features/profile/profile';
import { useI18n } from '../i18n/useI18n';

const outlined =
  'inline-flex h-10 items-center justify-center gap-2 rounded-full border px-4 font-semibold';

export function ContactLinks() {
  const { messages } = useI18n();
  const whatsapp = whatsappUrl();
  const { linkedin, github } = profile.basics.links;
  return (
    <div className="flex flex-wrap gap-2">
      {whatsapp && (
        <ExternalLink
          href={whatsapp}
          className={`${outlined} border-accent text-accent hover:bg-accent-soft`}
        >
          <MessageCircle size={18} aria-hidden="true" />
          {messages.profile.whatsapp}
        </ExternalLink>
      )}
      <ExternalLink href={linkedin} className={`${outlined} border-border-strong hover:bg-subtle`}>
        {messages.profile.linkedin}
      </ExternalLink>
      <ExternalLink href={github} className={`${outlined} border-border-strong hover:bg-subtle`}>
        {messages.profile.github}
      </ExternalLink>
    </div>
  );
}
