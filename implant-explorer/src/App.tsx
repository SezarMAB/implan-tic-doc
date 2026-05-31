import { Route, Routes } from 'react-router-dom';
import { DatasetProvider } from './components/DatasetProvider';
import { Header } from './components/Header';
import { PocBanner } from './components/PocBanner';
import { ImplantList } from './pages/ImplantList';
import { ImplantDetail } from './pages/ImplantDetail';

export default function App() {
  return (
    <DatasetProvider>
      <div className="flex min-h-screen flex-col">
        <Header />
        <PocBanner />
        <main className="flex-1">
          <Routes>
            <Route path="/" element={<ImplantList />} />
            <Route path="/implant/:id" element={<ImplantDetail />} />
            <Route path="*" element={<ImplantList />} />
          </Routes>
        </main>
        <footer className="border-t border-slate-200 bg-white py-4 text-center text-xs text-slate-400">
          Implant Explorer · research/reference POC · not for clinical use
        </footer>
      </div>
    </DatasetProvider>
  );
}
