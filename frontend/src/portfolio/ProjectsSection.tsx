import { ExternalLink as ExternalLinkIcon } from 'lucide-react';
import { ExternalLink } from '../components/ui/ExternalLink';
import { Pill } from '../components/ui/Pill';
import { ProjectBand } from '../components/ui/ProjectBand';
import { projectBrandClass } from '../components/ui/projectBrand';
import { type Localized, localize, profile } from '../features/profile/profile';
import { useI18n } from '../i18n/useI18n';
import { AskButton } from './AskButton';
import { Section } from './Section';

type Project = {
  id: string;
  name: string | Localized;
  summary: Localized;
  stack: string[];
  url?: string;
  freelance?: boolean;
};

// His own products: companies in his experience with a public site and a stack to show
const products: Project[] = profile.experience.flatMap((company) => {
  const stack = company.roles[0]?.stack;
  if (!company.url || !company.description || !stack) return [];
  const { id, company: name, description: summary, url } = company;
  return [{ id, name, summary, stack, url }];
});

/** His own product first, then the work for clients, whose code is private. */
export function ProjectsSection({ onAsk }: { onAsk: (question: string) => void }) {
  const { messages, locale } = useI18n();
  return (
    <Section id="projects" title={messages.nav.projects}>
      <ul className="flex flex-col gap-4">
        {products.map((project) => (
          <ProjectItem key={project.id} project={project} onAsk={onAsk} />
        ))}
      </ul>
      <p className="my-4 text-small text-muted">{localize(profile.projects.note, locale)}</p>
      <ul className="grid gap-4 sm:grid-cols-2">
        {profile.projects.items.map((project) => (
          <ProjectItem key={project.id} project={project} onAsk={onAsk} />
        ))}
      </ul>
    </Section>
  );
}

type ProjectItemProps = { project: Project; onAsk: (question: string) => void };

function ProjectItem({ project, onAsk }: ProjectItemProps) {
  const { messages, locale } = useI18n();
  const name = localize(project.name, locale);
  return (
    <li
      className={`flex flex-col overflow-hidden rounded-card border border-border ${projectBrandClass(project.id)}`}
    >
      <ProjectBand brand={project.id} />
      <div className="flex flex-1 flex-col gap-2.5 px-4 pt-2.5 pb-4">
        <div>
          <h3 className="text-card-title font-semibold">{name}</h3>
          {project.freelance && (
            <p className="text-label text-muted">{messages.portfolio.freelance}</p>
          )}
        </div>
        <p className="text-small">{localize(project.summary, locale)}</p>
        <ul className="flex flex-wrap gap-1.5">
          {project.stack.map((technology) => (
            <Pill key={technology}>{technology}</Pill>
          ))}
        </ul>
        <div className="mt-auto flex flex-wrap items-center gap-x-4 gap-y-2 pt-1">
          <AskButton about={name} onClick={() => onAsk(messages.portfolio.askProject(name))} />
          {project.url && (
            <ExternalLink
              href={project.url}
              className="inline-flex min-h-9 items-center gap-1.5 text-small font-semibold text-accent hover:text-text"
            >
              {new URL(project.url).host}
              <ExternalLinkIcon size={14} aria-hidden="true" />
            </ExternalLink>
          )}
        </div>
      </div>
    </li>
  );
}
