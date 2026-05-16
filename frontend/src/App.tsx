import { Outlet, Route, Routes } from "react-router-dom";

import { ErrorBoundary } from "@/components/ErrorBoundary";
import { PocBanner } from "@/components/PocBanner";
import { HistoryPage } from "@/pages/HistoryPage";
import { HomePage } from "@/pages/HomePage";
import { PlaceholderPage } from "@/pages/PlaceholderPage";
import { ResultPage } from "@/pages/ResultPage";
import { UploadPage } from "@/pages/UploadPage";

function Layout() {
  return (
    <div className="min-h-screen bg-slate-50">
      <PocBanner />
      <ErrorBoundary>
        <Outlet />
      </ErrorBoundary>
    </div>
  );
}

export function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route path="/" element={<HomePage />} />
        <Route path="/upload" element={<UploadPage />} />
        <Route path="/result/:caseId" element={<ResultPage />} />
        <Route path="/history" element={<HistoryPage />} />
        <Route path="*" element={<PlaceholderPage title="Not found" taskId="—" />} />
      </Route>
    </Routes>
  );
}
