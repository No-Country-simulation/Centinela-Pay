import { Outlet, Link, useLocation } from 'react-router-dom';

function Layout() {
  const location = useLocation();

  const isActive = (path) => location.pathname === path ? 'bg-blue-700' : 'hover:bg-blue-700';

  return (
    <div className="min-h-screen bg-gray-50">
      <nav className="bg-blue-600 text-white shadow-lg">
        <div className="max-w-7xl mx-auto px-4 py-4">
          <div className="flex items-center justify-between mb-4">
            <h1 className="text-2xl font-bold">Centinela Pay</h1>
            <p className="text-sm text-blue-100">Sistema de Detección de Fraude</p>
          </div>
          <div className="flex gap-4">
            <Link
              to="/"
              className={`px-4 py-2 rounded transition ${isActive('/')}`}
            >
              Dashboard
            </Link>
            <Link
              to="/analizar"
              className={`px-4 py-2 rounded transition ${isActive('/analizar')}`}
            >
              Analizar
            </Link>
            <Link
              to="/casos"
              className={`px-4 py-2 rounded transition ${isActive('/casos')}`}
            >
              Casos
            </Link>
          </div>
        </div>
      </nav>

      <main className="max-w-7xl mx-auto px-4 py-8">
        <Outlet />
      </main>

      <footer className="bg-gray-800 text-gray-300 text-center py-4 mt-12">
        <p className="text-sm">© 2024 Centinela Pay. Sistema de detección de fraude.</p>
      </footer>
    </div>
  );
}

export default Layout;
