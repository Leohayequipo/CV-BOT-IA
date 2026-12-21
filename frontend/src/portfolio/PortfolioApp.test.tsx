import { render, screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { beforeAll, describe, expect, it } from 'vitest';
import { profile } from '../features/profile/profile';
import { a11yViolations } from '../test/axe';
import { setViewport } from '../test/setup';
import { PortfolioApp } from './PortfolioApp';

function chat() {
  return screen.getByRole('region', { name: "Chat with Leonardo's assistant" });
}

function section(name: string) {
  return screen.getByRole('region', { name });
}

describe('the CV on the portfolio page', () => {
  it('shows every company, project, skill group and degree of the profile', () => {
    render(<PortfolioApp />);

    for (const { company } of profile.experience) {
      expect(within(section('Experience')).getByRole('heading', { name: company })).toBeVisible();
    }
    for (const { name } of profile.projects.items) {
      expect(within(section('Projects')).getByRole('heading', { name: name.en })).toBeVisible();
    }
    for (const { label } of profile.skills) {
      expect(within(section('Skills')).getByRole('heading', { name: label.en })).toBeVisible();
    }
    for (const { degree } of profile.education) {
      expect(within(section('Education')).getByRole('heading', { name: degree.en })).toBeVisible();
    }
  });

  it('shows his own product among the projects, with a link to it', () => {
    render(<PortfolioApp />);

    expect(within(section('Projects')).getByRole('link', { name: /servime\.net/ })).toHaveAttribute(
      'href',
      'https://servime.net/',
    );
  });

  it('links the header to sections that exist', () => {
    render(<PortfolioApp />);

    const links = within(screen.getByRole('navigation', { name: 'Sections' })).getAllByRole('link');

    expect(links).toHaveLength(5);
    for (const link of links) {
      expect(document.querySelector(link.getAttribute('href') ?? '')).toBeInTheDocument();
    }
  });

  it('switches to Spanish', async () => {
    const user = userEvent.setup();
    render(<PortfolioApp />);

    await user.click(screen.getByRole('button', { name: 'ES, Español' }));

    expect(section('Formación')).toBeVisible();
  });
});

describe('the assistant next to the CV, on a wide screen', () => {
  it('answers a question about a project in the chat beside it', async () => {
    const user = userEvent.setup();
    render(<PortfolioApp />);

    await user.click(
      screen.getByRole('button', { name: 'Ask about this: RAG document assistant' }),
    );

    expect(
      within(chat()).getByText('Tell me about his project: RAG document assistant'),
    ).toBeVisible();
    expect(await within(chat()).findByText('Leonardo builds AI products.')).toBeVisible();
    expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
  });

  it('passes axe (WCAG 2.2 AA)', async () => {
    render(<PortfolioApp />);

    expect(await a11yViolations()).toEqual([]);
  });
});

describe('the assistant on a phone', () => {
  // jsdom has the dialog element but not its methods; the end-to-end test uses the real ones
  beforeAll(() => {
    HTMLDialogElement.prototype.showModal = function () {
      this.setAttribute('open', '');
    };
    HTMLDialogElement.prototype.close = function () {
      this.removeAttribute('open');
      this.dispatchEvent(new Event('close'));
    };
  });

  it('opens over the page from the button at the bottom, and closes', async () => {
    setViewport('phone');
    const user = userEvent.setup();
    render(<PortfolioApp />);
    expect(screen.queryByRole('dialog')).not.toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: 'Ask his AI assistant' }));
    expect(within(screen.getByRole('dialog')).getByText(/^Hi, I'm Leonardo's/)).toBeVisible();

    await user.click(screen.getByRole('button', { name: 'Close chat' }));
    expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
  });

  it('opens with the question of the job it was asked about, and keeps it for later', async () => {
    setViewport('phone');
    const user = userEvent.setup();
    render(<PortfolioApp />);

    await user.click(screen.getByRole('button', { name: 'Ask about this: Simbel IA Studio' }));
    expect(
      within(screen.getByRole('dialog')).getByText('What did he do at Simbel IA Studio?'),
    ).toBeVisible();

    await user.click(screen.getByRole('button', { name: 'Close chat' }));
    await user.click(screen.getByRole('button', { name: 'Ask his AI assistant' }));
    expect(within(chat()).getByText('What did he do at Simbel IA Studio?')).toBeVisible();
  });
});
