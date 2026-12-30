import React from "react";
import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { Layout } from "./components/Layout";
import { AccessibilityProvider } from "./context/AccessibilityContext";
import { AuthProvider } from "./context/AuthContext";
import { LanguageProvider } from "./context/LanguageContext";
import { AboutPage } from "./pages/AboutPage";
import { AccessibilityPage } from "./pages/AccessibilityPage";
import { AdminPage } from "./pages/AdminPage";
import { AssistantPage } from "./pages/AssistantPage";
import { ContactPage } from "./pages/ContactPage";
import { HomePage } from "./pages/HomePage";
import { LearningHubPage } from "./pages/LearningHubPage";
import { MythBusterPage } from "./pages/MythBusterPage";
import { PublicUpdatesPage } from "./pages/PublicUpdatesPage";
import { SimplifyTranslatePage } from "./pages/SimplifyTranslatePage";
import { VoiceAssistantPage } from "./pages/VoiceAssistantPage";

export default function App() {
  return (
    <LanguageProvider>
      <AccessibilityProvider>
        <AuthProvider>
          <BrowserRouter>
            <Layout>
              <Routes>
                <Route path="/" element={<HomePage />} />
                <Route path="/assistant" element={<AssistantPage />} />
                <Route path="/voice" element={<VoiceAssistantPage />} />
                <Route path="/myth-buster" element={<MythBusterPage />} />
                <Route path="/learning-hub" element={<LearningHubPage />} />
                <Route path="/public-updates" element={<PublicUpdatesPage />} />
                <Route path="/simplify-translate" element={<SimplifyTranslatePage />} />
                <Route path="/accessibility" element={<AccessibilityPage />} />
                <Route path="/about" element={<AboutPage />} />
                <Route path="/contact" element={<ContactPage />} />
                <Route path="/admin" element={<AdminPage />} />
                <Route path="*" element={<Navigate to="/" replace />} />
              </Routes>
            </Layout>
          </BrowserRouter>
        </AuthProvider>
      </AccessibilityProvider>
    </LanguageProvider>
  );
}
