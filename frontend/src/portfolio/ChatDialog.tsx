import { type ComponentProps, useLayoutEffect, useRef } from 'react';
import { ChatPanel } from '../features/chat/ChatPanel';
import { useI18n } from '../i18n/useI18n';

type ChatDialogProps = Omit<ComponentProps<typeof ChatPanel>, 'className' | 'onClose'> & {
  onClosed: () => void;
};

/**
 * The chat over the whole screen. The native dialog keeps the keyboard inside, closes with
 * Escape and gives the focus back to the button that opened it.
 */
export function ChatDialog({ onClosed, ...panel }: ChatDialogProps) {
  const { messages } = useI18n();
  const dialog = useRef<HTMLDialogElement>(null);

  // Before the paint, so the panel never shows outside the dialog
  useLayoutEffect(() => {
    if (!dialog.current?.open) dialog.current?.showModal();
  }, []);

  return (
    <dialog
      ref={dialog}
      aria-label={messages.chat.assistant}
      onClose={onClosed}
      className="fixed inset-0 h-dvh max-h-none w-full max-w-none bg-card text-text open:flex"
    >
      <ChatPanel
        {...panel}
        onClose={() => dialog.current?.close()}
        className="mx-auto w-full max-w-[720px] flex-1"
      />
    </dialog>
  );
}
