import { ExternalLink as ExternalLinkIcon } from 'lucide-react';
import { ExternalLink } from '../../../components/ui/ExternalLink';
import { Pill } from '../../../components/ui/Pill';
import { ProjectBand } from '../../../components/ui/ProjectBand';
import { projectBrandClass } from '../../../components/ui/projectBrand';
import type { Citation } from '../api';
import { InlineText } from '../AnswerText';
import { CardFrame } from './CardFrame';
import type { ProjectCardData } from './cardData';

export function ProjectCard({ data, citations }: { data: ProjectCardData; citations: Citation[] }) {
  return (
    <CardFrame className={projectBrandClass(data.brand)}>
      <ProjectBand brand={data.brand} />
      <div className="flex flex-col gap-2.5 px-4 pt-2.5 pb-3.5">
        <div>
          <h3 className="text-card-title font-semibold">{data.name}</h3>
          <p className="text-small text-muted">{data.summary}</p>
        </div>
        <p className="text-small">
          {data.role} · {data.period}
        </p>
        <p className="text-small font-semibold text-accent">
          <InlineText text={data.highlight} citations={citations} />
        </p>
        <ul className="flex flex-wrap gap-1.5">
          {data.stack.map((technology) => (
            <Pill key={technology}>{technology}</Pill>
          ))}
        </ul>
        {data.url && (
          <ExternalLink
            href={data.url}
            className="inline-flex items-center gap-1.5 self-start text-small font-semibold text-accent hover:text-text"
          >
            {/* toCard only accepts addresses that parse */}
            {new URL(data.url).host}
            <ExternalLinkIcon size={14} aria-hidden="true" />
          </ExternalLink>
        )}
      </div>
    </CardFrame>
  );
}
