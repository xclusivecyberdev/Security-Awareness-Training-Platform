import React, { useState, useEffect } from 'react';
import { useTranslation } from 'react-i18next';
import { Link } from 'react-router-dom';
import api from '../../api/client';
import './Dashboard.css';

const Dashboard = () => {
  const { t } = useTranslation();
  const [dashboardData, setDashboardData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const fetchDashboardData = async () => {
    try {
      const response = await api.get('/analytics/dashboard/user/');
      setDashboardData(response.data);
    } catch (error) {
      console.error('Error fetching dashboard data:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return <div className="loading">{t('common.loading')}</div>;
  }

  if (!dashboardData) {
    return <div className="error">Failed to load dashboard data</div>;
  }

  const { user_stats, courses, quizzes, certificates } = dashboardData;

  return (
    <div className="dashboard">
      <h1>{t('dashboard.welcome')}</h1>

      <div className="stats-grid">
        <div className="stat-card">
          <h3>{t('dashboard.points')}</h3>
          <p className="stat-value">{user_stats.total_points}</p>
        </div>

        <div className="stat-card">
          <h3>{t('dashboard.level')}</h3>
          <p className="stat-value">{user_stats.level}</p>
        </div>

        <div className="stat-card">
          <h3>{t('dashboard.streak')}</h3>
          <p className="stat-value">{user_stats.current_streak}</p>
        </div>

        <div className="stat-card">
          <h3>{t('dashboard.certificates')}</h3>
          <p className="stat-value">{certificates}</p>
        </div>
      </div>

      <div className="dashboard-section">
        <h2>Course Progress</h2>
        <div className="card">
          <div className="progress-stats">
            <div>
              <p>Total Courses: {courses.total}</p>
              <p>Completed: {courses.completed}</p>
              <p>In Progress: {courses.in_progress}</p>
            </div>
            <div className="progress-circle">
              <p>{courses.completion_rate.toFixed(1)}%</p>
              <span>Completion Rate</span>
            </div>
          </div>
        </div>
      </div>

      <div className="dashboard-section">
        <h2>Quiz Performance</h2>
        <div className="card">
          <p>Total Quizzes Taken: {quizzes.total}</p>
          <p>Passed: {quizzes.passed}</p>
          <p>Average Score: {quizzes.average_score}%</p>
        </div>
      </div>

      <div className="dashboard-actions">
        <Link to="/courses" className="btn btn-primary">
          Browse Courses
        </Link>
        <Link to="/quizzes" className="btn btn-secondary">
          Take a Quiz
        </Link>
        <Link to="/scenarios" className="btn btn-secondary">
          Try Scenarios
        </Link>
      </div>
    </div>
  );
};

export default Dashboard;
