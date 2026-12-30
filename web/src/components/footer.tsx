import { BookOpen, Download } from 'lucide-react';
import { Link } from 'react-router';
import logoImg from '../assets/logo.png';
import fotoDiGruppo from '../assets/fotoDiGruppo.jpeg';
import { RegolamentoButton } from './Regolamento';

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
            <img src={fotoDiGruppo} alt="Il gruppo di Gamelens" />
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
          <RegolamentoButton className="ft-rules">
            <BookOpen size={16} aria-hidden /> Regolamento e linee guida
          </RegolamentoButton>
          <Link to="/download">
            <Download size={16} aria-hidden /> Scarica Client Desktop
          </Link>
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
        <Link className="logo" to="/">
          <img src={logoImg} alt="Gamelens" />
        </Link>
        <span>© {new Date().getFullYear()} Gamelens</span>
      </div>
    </footer>
  );
}

export default Footer;
