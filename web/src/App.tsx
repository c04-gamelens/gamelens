import { BrowserRouter, Link, Navigate, Route, Routes } from 'react-router';
import { DevAuthSwitch } from './auth';
import { Footer } from './components/footer';
import { Navbar } from './components/navbar';
import { AuthPage } from './pages/AuthPage';
import { HomePage } from './pages/HomePage';

export default function App() {
  return (
    <BrowserRouter>
      <Navbar />
      <Routes>
        <Route path="/" element={<HomePage />} />
        <Route path="/accedi" element={<AuthPage />} />
        <Route path="/registrati" element={<Navigate to="/accedi" replace />} />
        <Route path="/post/:id" element={<Navigate to="/" replace />} />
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
