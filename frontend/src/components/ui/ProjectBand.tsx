import { createElement } from 'react';
import { projectIcon } from './projectBrand';

/** The dotted band at the top of a project's card, with its logo tile over the edge. */
export function ProjectBand({ brand }: { brand?: string | null | undefined }) {
  return (
    <div aria-hidden="true">
      <div
        className="h-11 bg-(--brand-band)"
        style={{
          backgroundImage: 'radial-gradient(var(--brand-dot) 1.3px, transparent 1.5px)',
          backgroundSize: '14px 14px',
        }}
      />
      <span className="-mt-[26px] ml-4 flex size-[52px] items-center justify-center rounded-card border-3 border-card bg-(--brand-tile) text-(--brand-ink)">
        {createElement(projectIcon(brand), { size: 22 })}
      </span>
    </div>
  );
}
