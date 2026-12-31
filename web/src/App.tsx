import { BrowserRouter, Link, Route, Routes } from 'react-router';
import { DevAuthSwitch } from './auth';
import { Footer } from './components/footer';
import { Navbar } from './components/navbar';
import { AuthPage } from './pages/AuthPage';
import { HomePage } from './pages/HomePage';
import { ModificaProfiloPage } from './pages/ModificaProfiloPage';
import { ProfiloPage } from './pages/ProfiloPage';
import { CaricaProvider } from './components/CaricaScatto';

export default function App() {
  return (
    <BrowserRouter>
      <CaricaProvider>
        <Navbar />
        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="/accedi" element={<AuthPage mode="accedi" />} />
          <Route path="/registrati" element={<AuthPage mode="registrati" />} />
          <Route path="/post/:id" element={<HomePage />} />
          <Route path="/utenti/:id" element={<ProfiloPage />} />
          <Route path="/utenti/:id/post/:postId" element={<ProfiloPage />} />
          <Route
            path="/utenti/:id/modifica"
            element={<ModificaProfiloPage />}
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
      </CaricaProvider>
    </BrowserRouter>
  );
}
