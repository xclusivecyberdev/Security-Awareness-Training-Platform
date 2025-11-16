import i18n from 'i18next';
import { initReactI18next } from 'react-i18next';
import LanguageDetector from 'i18next-browser-languagedetector';

const resources = {
  en: {
    translation: {
      // Navigation
      'nav.dashboard': 'Dashboard',
      'nav.courses': 'Courses',
      'nav.quizzes': 'Quizzes',
      'nav.scenarios': 'Scenarios',
      'nav.leaderboard': 'Leaderboard',
      'nav.certificates': 'Certificates',
      'nav.profile': 'Profile',
      'nav.logout': 'Logout',

      // Common
      'common.loading': 'Loading...',
      'common.error': 'Error',
      'common.success': 'Success',
      'common.save': 'Save',
      'common.cancel': 'Cancel',
      'common.delete': 'Delete',
      'common.edit': 'Edit',
      'common.view': 'View',
      'common.close': 'Close',

      // Auth
      'auth.login': 'Login',
      'auth.register': 'Register',
      'auth.email': 'Email',
      'auth.password': 'Password',
      'auth.firstName': 'First Name',
      'auth.lastName': 'Last Name',

      // Dashboard
      'dashboard.welcome': 'Welcome back',
      'dashboard.points': 'Total Points',
      'dashboard.level': 'Level',
      'dashboard.streak': 'Day Streak',
      'dashboard.certificates': 'Certificates',

      // Courses
      'courses.title': 'Training Courses',
      'courses.enroll': 'Enroll Now',
      'courses.continue': 'Continue Learning',
      'courses.completed': 'Completed',

      // Accessibility
      'a11y.skipToContent': 'Skip to main content',
      'a11y.mainContent': 'Main content',
      'a11y.navigation': 'Navigation',
    },
  },
  es: {
    translation: {
      'nav.dashboard': 'Panel',
      'nav.courses': 'Cursos',
      'nav.quizzes': 'Cuestionarios',
      'nav.scenarios': 'Escenarios',
      'nav.leaderboard': 'Tabla de Clasificación',
      'nav.certificates': 'Certificados',
      'nav.profile': 'Perfil',
      'nav.logout': 'Cerrar Sesión',

      'common.loading': 'Cargando...',
      'common.error': 'Error',
      'common.success': 'Éxito',

      'auth.login': 'Iniciar Sesión',
      'auth.register': 'Registrarse',
      'auth.email': 'Correo Electrónico',
      'auth.password': 'Contraseña',

      'dashboard.welcome': 'Bienvenido de nuevo',
      'dashboard.points': 'Puntos Totales',
      'dashboard.level': 'Nivel',
      'dashboard.streak': 'Racha de Días',

      'courses.title': 'Cursos de Formación',
      'courses.enroll': 'Inscribirse Ahora',
    },
  },
  fr: {
    translation: {
      'nav.dashboard': 'Tableau de bord',
      'nav.courses': 'Cours',
      'nav.quizzes': 'Quiz',
      'nav.scenarios': 'Scénarios',
      'nav.leaderboard': 'Classement',
      'nav.certificates': 'Certificats',
      'nav.profile': 'Profil',

      'auth.login': 'Connexion',
      'auth.register': "S'inscrire",

      'dashboard.welcome': 'Bon retour',
      'courses.title': 'Cours de formation',
    },
  },
};

i18n
  .use(LanguageDetector)
  .use(initReactI18next)
  .init({
    resources,
    fallbackLng: 'en',
    interpolation: {
      escapeValue: false,
    },
  });

export default i18n;
