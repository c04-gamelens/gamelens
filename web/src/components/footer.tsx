const icon = {
  fill: 'none',
  stroke: 'currentColor',
  strokeWidth: 1.8,
  'aria-hidden': true,
} as const;

export function Footer() {
  return (
    <footer className="ft">
      <div className="ft-main">
        <section className="ft-about">
          <div className="ft-photo">
            <svg viewBox="0 0 24 24" width="56" {...icon}>
              <circle cx="9" cy="8" r="3" />
              <circle cx="17" cy="9" r="2.5" />
              <path d="M3 20c0-8 12-8 12 0M15 14c4-1 6 2 6 5" />
            </svg>
          </div>
          <div>
            <h2>CHI SIAMO</h2>
            <p>
              Gamelens è la piattaforma dedicata interamente all’in-game
              photography. Uniamo passione, creatività e tecnologia per
              valorizzare l’arte visiva all’interno dei videogiochi.
            </p>
          </div>
        </section>

        <nav className="ft-nav" aria-label="Navigazione nel footer">
          <h2>Navigazione</h2>
          <a href="/regolamento">
            Regolamento e Linee guida{' '}
            <svg viewBox="0 0 24 24" width="14" {...icon}>
              <path d="M6 3h9l4 4v14H6zM9 11h7M9 15h7" />
            </svg>
          </a>
          <a href="/download">Scarica Client Desktop</a>
        </nav>

        <button
          type="button"
          className="ft-top"
          onClick={() => window.scrollTo({ top: 0, behavior: 'smooth' })}
        >
          <svg viewBox="0 0 24 24" width="40" {...icon}>
            <circle cx="12" cy="12" r="10" />
            <path d="M12 17V7M8 11l4-4 4 4" />
          </svg>
          <span>
            Ritorna
            <br />
            all’inizio
          </span>
        </button>
      </div>

      <div className="ft-bottom">
        <svg viewBox="0 0 32 24" width="30" {...icon}>
          <path d="M2 7h7l3-4h9l3 4h6v14H2z" />
          <circle cx="17" cy="13" r="5" />
        </svg>
        © {new Date().getFullYear()} Gamelens
      </div>
    </footer>
  );
}

export default Footer;
