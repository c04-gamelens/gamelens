import { BrowserRouter, Link, Navigate, Route, Routes } from 'react-router';
import { DevAuthSwitch } from './auth';
import { Footer } from './components/footer';
import { Navbar } from './components/navbar';
import { HomePage } from './pages/HomePage';

export default function App() {
  return (
    <BrowserRouter>
      <Navbar />
      <Routes>
        <Route path="/" element={<HomePage />} />
        <Route path="/accedi" element={<Navigate to="/" replace />} />
        <Route path="/registrati" element={<Navigate to="/" replace />} />
        <Route
          path="/post/:id"
          element={
            <main className="container">
              <p className="gl-state">
                Pagina in arrivo. <Link to="/">Torna alla home</Link>
              </p>
            </main>
          }
        />
        <Route
          path="*"
          element={
            <main className="container">
              <p className="gl-state">
                Pagina in arrivo. <Link to="/">Torna alla home</Link>
              </p>
            </main>
          }
        />
      </Routes>
      <Footer />
      <DevAuthSwitch />
    </BrowserRouter>
  );
}
