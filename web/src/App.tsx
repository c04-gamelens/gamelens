import { BrowserRouter, Route, Routes } from 'react-router';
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
        <Route path="/accedi" element={<AuthPage mode="accedi" />} />
        <Route path="/registrati" element={<AuthPage mode="registrati" />} />
      </Routes>
      <Footer />
      <DevAuthSwitch />
    </BrowserRouter>
  );
}
