export function Footer() {
  return (
    <footer className="footer">
      <span>© {new Date().getFullYear()} GameLens</span>
      <nav>
        <a href="#">Informazioni</a>
        <a href="#">Privacy</a>
        <a href="#">Contatti</a>
      </nav>
    </footer>
  );
}
