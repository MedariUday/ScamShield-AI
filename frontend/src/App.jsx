import React from 'react';
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext';
import { ToastProvider } from './context/ToastContext';
import ProtectedRoute from './components/ProtectedRoute';
import DashboardLayout from './layouts/DashboardLayout';

import LandingPage from './pages/LandingPage';
import LoginPage from './pages/LoginPage';
import RegisterPage from './pages/RegisterPage';
import ForgotPasswordPage from './pages/ForgotPasswordPage';
import DashboardPage from './pages/DashboardPage';
import MessageScannerPage from './pages/MessageScannerPage';
import EmailScannerPage from './pages/EmailScannerPage';
import UrlScannerPage from './pages/UrlScannerPage';
import ScanHistoryPage from './pages/ScanHistoryPage';
import ReportScamPage from './pages/ReportScamPage';
import MLInsightsPage from './pages/MLInsightsPage';
import ProfilePage from './pages/ProfilePage';
import AdminDashboardPage from './pages/AdminDashboardPage';

export default function App() {
  return (
    <ToastProvider>
      <AuthProvider>
        <BrowserRouter>
          <Routes>
            {/* Public Routes */}
            <Route path="/" element={<LandingPage />} />
            <Route path="/login" element={<LoginPage />} />
            <Route path="/register" element={<RegisterPage />} />
            <Route path="/forgot-password" element={<ForgotPasswordPage />} />

            {/* Protected Authenticated Routes */}
            <Route
              element={
                <ProtectedRoute>
                  <DashboardLayout />
                </ProtectedRoute>
              }
            >
              <Route path="/dashboard" element={<DashboardPage />} />
              <Route path="/scan/message" element={<MessageScannerPage />} />
              <Route path="/scan/email" element={<EmailScannerPage />} />
              <Route path="/scan/url" element={<UrlScannerPage />} />
              <Route path="/history" element={<ScanHistoryPage />} />
              <Route path="/report" element={<ReportScamPage />} />
              <Route path="/ml-insights" element={<MLInsightsPage />} />
              <Route path="/profile" element={<ProfilePage />} />

              {/* Strictly Admin-Only Route */}
              <Route
                path="/admin"
                element={
                  <ProtectedRoute adminOnly>
                    <AdminDashboardPage />
                  </ProtectedRoute>
                }
              />
            </Route>

            {/* Fallback */}
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </BrowserRouter>
      </AuthProvider>
    </ToastProvider>
  );
}
