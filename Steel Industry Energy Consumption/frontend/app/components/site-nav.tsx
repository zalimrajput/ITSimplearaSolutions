import Link from "next/link";

export default function SiteNav() {
  return (
    <header className="site-header">
      <div className="header-inner">
        <Link className="brand" href="/" aria-label="Forge Energy home">
          <span className="brand-mark" aria-hidden="true">
            <svg viewBox="0 0 32 32" fill="none">
              <path
                d="M5 23.5V8.5h5.2l5.8 8.1 5.8-8.1H27v15h-5V16l-6 7.8L10 16v7.5H5Z"
                fill="currentColor"
              />
            </svg>
          </span>
          <span className="brand-copy">
            <strong>FORGE</strong>
            <span>ENERGY INTELLIGENCE</span>
          </span>
        </Link>

        <nav className="nav-links" aria-label="Main navigation">
          <Link className="nav-link" href="/dashboard">
            Dashboard
          </Link>
          <Link className="nav-link" href="/predict">
            Prediction
          </Link>
        </nav>

        <div className="header-status">
          <span className="status-dot" />
          <span>Model workspace</span>
        </div>
      </div>
    </header>
  );
}
