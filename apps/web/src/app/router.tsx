import { Route, Routes } from "react-router-dom";
import { AppShell } from "@/components/layout/AppShell";

export function AppRouter() {
  return (
    <Routes>
      <Route path="/" element={<AppShell />} />
      <Route path="/schema" element={<AppShell />} />
      <Route path="/schema/:table" element={<AppShell />} />
      <Route path="/inspector" element={<AppShell />} />
      <Route path="/inspector/:table" element={<AppShell />} />
    </Routes>
  );
}
