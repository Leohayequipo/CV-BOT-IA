import { StrictMode, startTransition } from 'react';
import { createRoot } from 'react-dom/client';
import '../styles/index.css';
import { PortfolioApp } from './PortfolioApp';

const root = document.getElementById('root');
if (!root) {
  throw new Error('portfolio/index.html has no #root element');
}

// As a transition, so the first render doesn't block the main thread (see src/main.tsx)
startTransition(() => {
  createRoot(root).render(
    <StrictMode>
      <PortfolioApp />
    </StrictMode>,
  );
});
