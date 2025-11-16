import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { useAuthStore } from './store/authStore';

// Layouts
import Layout from './components/Layout/Layout';
import AdminLayout from './components/Layout/AdminLayout';

// Public Pages
import Login from './pages/Auth/Login';
import Register from './pages/Auth/Register';

// User Pages
import Dashboard from './pages/Dashboard/Dashboard';
import CourseList from './pages/Courses/CourseList';
import CourseDetail from './pages/Courses/CourseDetail';
import QuizList from './pages/Quizzes/QuizList';
import QuizTake from './pages/Quizzes/QuizTake';
import ScenarioList from './pages/Scenarios/ScenarioList';
import ScenarioPlay from './pages/Scenarios/ScenarioPlay';
import Leaderboard from './pages/Gamification/Leaderboard';
import Certificates from './pages/Certificates/Certificates';
import Profile from './pages/Profile/Profile';

// Admin Pages
import AdminDashboard from './pages/Admin/AdminDashboard';
import PhishingCampaigns from './pages/Admin/PhishingCampaigns';
import UserManagement from './pages/Admin/UserManagement';
import Reports from './pages/Admin/Reports';

import './App.css';

// Protected Route Component
const ProtectedRoute = ({ children }) => {
  const { isAuthenticated } = useAuthStore();
  return isAuthenticated ? children : <Navigate to="/login" />;
};

// Admin Route Component
const AdminRoute = ({ children }) => {
  const { isAuthenticated, user } = useAuthStore();
  const isAdmin = user?.role === 'admin' || user?.role === 'super_admin' || user?.role === 'manager';

  if (!isAuthenticated) {
    return <Navigate to="/login" />;
  }

  return isAdmin ? children : <Navigate to="/" />;
};

function App() {
  return (
    <Router>
      <Routes>
        {/* Public Routes */}
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />

        {/* Protected User Routes */}
        <Route
          path="/"
          element={
            <ProtectedRoute>
              <Layout />
            </ProtectedRoute>
          }
        >
          <Route index element={<Dashboard />} />
          <Route path="courses" element={<CourseList />} />
          <Route path="courses/:slug" element={<CourseDetail />} />
          <Route path="quizzes" element={<QuizList />} />
          <Route path="quizzes/:id" element={<QuizTake />} />
          <Route path="scenarios" element={<ScenarioList />} />
          <Route path="scenarios/:id" element={<ScenarioPlay />} />
          <Route path="leaderboard" element={<Leaderboard />} />
          <Route path="certificates" element={<Certificates />} />
          <Route path="profile" element={<Profile />} />
        </Route>

        {/* Protected Admin Routes */}
        <Route
          path="/admin"
          element={
            <AdminRoute>
              <AdminLayout />
            </AdminRoute>
          }
        >
          <Route index element={<AdminDashboard />} />
          <Route path="phishing" element={<PhishingCampaigns />} />
          <Route path="users" element={<UserManagement />} />
          <Route path="reports" element={<Reports />} />
        </Route>

        {/* Catch all */}
        <Route path="*" element={<Navigate to="/" />} />
      </Routes>
    </Router>
  );
}

export default App;
