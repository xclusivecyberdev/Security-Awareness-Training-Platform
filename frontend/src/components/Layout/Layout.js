import React, { useEffect } from 'react';
import { Outlet, Link, useNavigate } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { useAuthStore } from '../../store/authStore';
import './Layout.css';

const Layout = () => {
  const { t } = useTranslation();
  const { user, logout, fetchUser } = useAuthStore();
  const navigate = useNavigate();

  useEffect(() => {
    fetchUser();
  }, [fetchUser]);

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <div className="layout">
      <a href="#main-content" className="skip-to-content">
        {t('a11y.skipToContent')}
      </a>

      <nav className="navbar" role="navigation" aria-label={t('a11y.navigation')}>
        <div className="nav-container">
          <Link to="/" className="nav-brand">
            Security Training
          </Link>

          <ul className="nav-menu">
            <li>
              <Link to="/">{t('nav.dashboard')}</Link>
            </li>
            <li>
              <Link to="/courses">{t('nav.courses')}</Link>
            </li>
            <li>
              <Link to="/quizzes">{t('nav.quizzes')}</Link>
            </li>
            <li>
              <Link to="/scenarios">{t('nav.scenarios')}</Link>
            </li>
            <li>
              <Link to="/leaderboard">{t('nav.leaderboard')}</Link>
            </li>
            <li>
              <Link to="/certificates">{t('nav.certificates')}</Link>
            </li>
          </ul>

          <div className="nav-user">
            {user && (
              <>
                <Link to="/profile" className="user-profile">
                  {user.first_name} {user.last_name}
                </Link>
                <button onClick={handleLogout} className="btn btn-secondary">
                  {t('nav.logout')}
                </button>
              </>
            )}
          </div>
        </div>
      </nav>

      <main id="main-content" className="main-content" role="main">
        <Outlet />
      </main>

      <footer className="footer">
        <p>&copy; 2024 Security Awareness Training Platform. All rights reserved.</p>
      </footer>
    </div>
  );
};

export default Layout;
