import { Sparkles } from 'lucide-react';
import { useState } from 'react';
import { ChatPanel } from '../features/chat/ChatPanel';
import { focusQuestionBox, QUESTION_BOX_ID } from '../features/chat/questionBox';
import { useChat } from '../features/chat/useChat';
import { useTheme } from '../features/theme/useTheme';
import { I18nProvider } from '../i18n/I18nProvider';
import { useI18n } from '../i18n/useI18n';
import { useIsWide } from '../lib/useMediaQuery';
import { ChatDialog } from './ChatDialog';
import { ContactSection } from './ContactSection';
import { EducationSection } from './EducationSection';
import { ExperienceSection } from './ExperienceSection';
import { Intro } from './Intro';
import { PortfolioHeader } from './PortfolioHeader';
import { ProjectsSection } from './ProjectsSection';
import { SkillsSection } from './SkillsSection';

/**
 * The CV as a portfolio page, with the assistant next to it (ADR-041).
 *
 * Wide screens keep the chat in view while the CV scrolls. Narrower ones open it over the whole
 * screen, from the button at the bottom or from any "Ask about this".
 */
export function PortfolioApp() {
  return (
    <I18nProvider>
      <Page />
    </I18nProvider>
  );
}

function Page() {
  const { messages } = useI18n();
  const { theme, toggleTheme } = useTheme();
  const chat = useChat();
  const wide = useIsWide();
  const [chatOpen, setChatOpen] = useState(false);

  const ask = (question: string) => {
    chat.ask(question);
    if (!wide) setChatOpen(true);
  };
  const panel = {
    conversation: chat.messages,
    busy: chat.busy,
    limited: chat.limited,
    onAsk: chat.ask,
    onRetry: chat.retry,
    onStop: chat.stop,
    onReset: chat.reset,
    onSendContact: chat.confirmContact,
  };

  return (
    <div id="top">
      {wide && (
        <a
          href={`#${QUESTION_BOX_ID}`}
          onClick={(event) => {
            event.preventDefault();
            focusQuestionBox();
          }}
          className="sr-only focus:not-sr-only focus:fixed focus:top-3 focus:left-3 focus:z-50 focus:rounded-full focus:bg-accent focus:px-4 focus:py-2 focus:font-semibold focus:text-accent-ink"
        >
          {messages.site.skipToQuestion}
        </a>
      )}
      <PortfolioHeader theme={theme} onToggleTheme={toggleTheme} />
      <div className="mx-auto flex max-w-[1160px] items-start gap-6 px-3.5 pt-4 pb-24 md:px-4 md:pt-6 lg:pb-8">
        <main className="flex min-w-0 flex-1 flex-col gap-4">
          <Intro activeNode={chat.graphNode} />
          <ExperienceSection onAsk={ask} />
          <ProjectsSection onAsk={ask} />
          <SkillsSection />
          <EducationSection />
          <ContactSection />
        </main>
        {wide && (
          // 56 px of header and 24 px of margin above, and the same margin below
          <div className="sticky top-20 flex h-[calc(100dvh-104px)] w-[400px] shrink-0">
            <ChatPanel {...panel} compact className="flex-1 rounded-card border border-border" />
          </div>
        )}
      </div>
      {!wide && (
        <div className="fixed inset-x-0 bottom-0 border-t border-border bg-card px-3.5 py-2.5">
          <button
            type="button"
            onClick={() => setChatOpen(true)}
            className="mx-auto flex h-11 w-full max-w-[480px] items-center justify-center gap-2 rounded-full bg-accent font-semibold text-accent-ink hover:brightness-108"
          >
            <Sparkles size={18} aria-hidden="true" />
            {messages.portfolio.openChat}
          </button>
        </div>
      )}
      {!wide && chatOpen && <ChatDialog {...panel} onClosed={() => setChatOpen(false)} />}
    </div>
  );
}
