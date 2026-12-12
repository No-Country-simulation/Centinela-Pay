import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Layout from './components/Layout';
import Dashboard from './pages/Dashboard';
import Analizar from './pages/Analizar';
import Casos from './pages/Casos';
import DetalleCaso from './pages/DetalleCaso';

function App() {
  return (
    <Router>
      <Routes>
        <Route element={<Layout />}>
          <Route path="/" element={<Dashboard />} />
          <Route path="/analizar" element={<Analizar />} />
          <Route path="/casos" element={<Casos />} />
          <Route path="/casos/:id" element={<DetalleCaso />} />
        </Route>
      </Routes>
    </Router>
  );
}

export default App;
