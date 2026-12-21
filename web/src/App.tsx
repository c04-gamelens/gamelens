import { BrowserRouter, Route, Routes } from 'react-router';
import { DevAuthSwitch } from './auth';
import { Footer } from './components/Footer';
import { Navbar } from './components/Navbar';
import { HomePage } from './pages/HomePage';
import { LoginPage } from './pages/LoginPage';

export default function App() {
  return (
    <BrowserRouter>
      <Navbar />
      <Routes>
        <Route path="/" element={<HomePage />} />
        <Route path="/login" element={<LoginPage />} />
      </Routes>
      <Footer />
      <DevAuthSwitch />
    </BrowserRouter>
  );
}
