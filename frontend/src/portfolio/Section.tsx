import type { ReactNode } from 'react';
import { Card } from '../components/ui/Card';

type SectionProps = {
  // The header links to it
  id: string;
  title: string;
  children: ReactNode;
};

/** One titled block of the page. The scroll margin keeps its title clear of the header. */
export function Section({ id, title, children }: SectionProps) {
  return (
    <Card id={id} aria-labelledby={`${id}-title`} className="scroll-mt-[72px] p-4 md:p-6">
      <h2 id={`${id}-title`} className="mb-4 text-name font-semibold">
        {title}
      </h2>
      {children}
    </Card>
  );
}
