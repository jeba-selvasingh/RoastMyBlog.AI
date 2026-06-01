type Props = {
  message: string;
};

export function DemoModeBanner({ message }: Props) {
  return (
    <aside className="demo-mode-banner" role="status" aria-live="polite">
      <span className="demo-mode-banner__label">Demo mode</span>
      <p className="demo-mode-banner__text">{message}</p>
    </aside>
  );
}
