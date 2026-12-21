import { LayoutGrid, type LucideIcon, Utensils } from 'lucide-react';

// Projects with their own colours and logo icon in DESIGN.md; any other uses the teal set
const BRANDS: Partial<Record<string, LucideIcon>> = { servime: Utensils };

type Brand = string | null | undefined;

export function projectIcon(brand: Brand): LucideIcon {
  return (brand && BRANDS[brand]) || LayoutGrid;
}

/** The class with the colours ProjectBand reads, for the card around it. */
export function projectBrandClass(brand: Brand): string {
  return brand && BRANDS[brand] ? `project-brand brand-${brand}` : 'project-brand';
}
