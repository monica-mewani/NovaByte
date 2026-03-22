import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { Toaster } from 'react-hot-toast';
import { ThemeProvider } from './contexts/ThemeContext';
import { ErrorBoundary } from './components/common/ErrorBoundary';
import { DashboardLayout } from './components/layout/DashboardLayout';
import { AuthProvider, useAuth } from './contexts/AuthContext';

// Protected Route Wrapper
const ProtectedRoute = ({ children }: { children: React.ReactNode }) => {
  const { isAuthenticated, isLoading } = useAuth();
  if (isLoading) return <div className="min-h-screen flex items-center justify-center"><div className="w-8 h-8 border-4 border-primary-500 border-t-transparent rounded-full animate-spin"></div></div>;
  if (!isAuthenticated) return <Navigate to="/login" replace />;
  return <>{children}</>;
};

// Auth Pages
import { LoginPage } from './pages/LoginPage';
import { SignupPage } from './pages/SignupPage';
import { ForgotPasswordPage } from './pages/ForgotPasswordPage';
import { ResetPasswordPage } from './pages/ResetPasswordPage';

// App Pages
import { AppDashboardPage } from './pages/AppDashboardPage';
import { ChatPage } from './pages/ChatPage';
import { ChecklistPage } from './pages/ChecklistPage';
import { ProfileSetupPage } from './pages/ProfileSetupPage';
import { KnowledgeBasePage } from './pages/KnowledgeBasePage';
import { AdminDashboardPage } from './pages/AdminDashboardPage';
import { TimelinePage } from './pages/TimelinePage';
import { IntegrationsPage } from './pages/IntegrationsPage';
import { AnalyticsPage } from './pages/AnalyticsPage';
import { RoadmapPage } from './pages/RoadmapPage';
import { SettingsPage } from './pages/SettingsPage';

function App() {
  return (
    <ThemeProvider>
      <AuthProvider>
        <ErrorBoundary>
        <Toaster
          position="top-right"
          toastOptions={{
            className: '!bg-(--bg-card) !text-(--text-primary) !border !border-(--border-default) !shadow-lg',
            duration: 3000,
          }}
        />
        <BrowserRouter>
          <Routes>
            {/* Auth Routes */}
            <Route path="/login" element={<LoginPage />} />
            <Route path="/signup" element={<SignupPage />} />
            <Route path="/forgot-password" element={<ForgotPasswordPage />} />
            <Route path="/reset-password" element={<ResetPasswordPage />} />

            {/* Dashboard App Routes - Protected */}
            <Route path="/app" element={
              <ProtectedRoute>
                <DashboardLayout />
              </ProtectedRoute>
            }>
              <Route index element={<Navigate to="dashboard" replace />} />
              <Route path="dashboard" element={<AppDashboardPage />} />
              <Route path="chat" element={<ChatPage />} />
              <Route path="checklist" element={<ChecklistPage />} />
              <Route path="profile" element={<ProfileSetupPage />} />
              <Route path="knowledge" element={<KnowledgeBasePage />} />
              <Route path="admin" element={<AdminDashboardPage />} />
              <Route path="timeline" element={<TimelinePage />} />
              <Route path="integrations" element={<IntegrationsPage />} />
              <Route path="analytics" element={<AnalyticsPage />} />
              <Route path="settings" element={<SettingsPage />} />
              <Route path="roadmap" element={<RoadmapPage />} />
            </Route>

            {/* Root Route redirects to App Login */}
            <Route path="/" element={<Navigate to="/login" replace />} />

            {/* Catch-all */}
            <Route path="*" element={<Navigate to="/login" replace />} />
          </Routes>
        </BrowserRouter>
      </ErrorBoundary>
      </AuthProvider>
    </ThemeProvider>
  );
}

export default App;
