import { useState } from 'react';
import StatCard from '../components/StatCard';
import TransactionTable from '../components/TransactionTable';
import { Link } from 'react-router-dom';

function Dashboard() {
  const [transactions] = useState([
    {
      id: 1,
      amount: 150.50,
      score: 25,
      status: 'approved',
      date: '2024-12-12',
      device: 'Desktop',
    },
    {
      id: 2,
      amount: 2500.00,
      score: 65,
      status: 'review',
      date: '2024-12-12',
      device: 'Mobile',
    },
    {
      id: 3,
      amount: 5000.00,
      score: 85,
      status: 'blocked',
      date: '2024-12-12',
      device: 'Desktop',
    },
    {
      id: 4,
      amount: 320.00,
      score: 15,
      status: 'approved',
      date: '2024-12-11',
      device: 'Desktop',
    },
    {
      id: 5,
      amount: 1800.00,
      score: 55,
      status: 'review',
      date: '2024-12-11',
      device: 'Tablet',
    },
  ]);

  const totalTransactions = transactions.length;
  const mediumRisk = transactions.filter((t) => t.score >= 30 && t.score < 70).length;
  const highRisk = transactions.filter((t) => t.score >= 70).length;

  return (
    <div className="space-y-8">
      <div className="flex justify-between items-center">
        <h2 className="text-3xl font-bold text-gray-900">Dashboard</h2>
        <Link
          to="/analizar"
          className="bg-blue-600 text-white px-6 py-2 rounded-lg hover:bg-blue-700 transition"
        >
          + Analizar Transacción
        </Link>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <StatCard
          title="Total Transacciones"
          value={totalTransactions}
          color="blue"
        />
        <StatCard
          title="Riesgo Medio"
          value={mediumRisk}
          color="yellow"
          subtitle="Requieren revisión"
        />
        <StatCard
          title="Riesgo Alto"
          value={highRisk}
          color="red"
          subtitle="Recomendado bloqueo"
        />
      </div>

      <div className="bg-white rounded-lg shadow-md p-6">
        <div className="flex justify-between items-center mb-6">
          <h3 className="text-xl font-semibold text-gray-900">
            Transacciones Recientes
          </h3>
          <Link
            to="/casos"
            className="text-blue-600 hover:text-blue-800 text-sm font-medium"
          >
            Ver todas →
          </Link>
        </div>
        <TransactionTable transactions={transactions.slice(0, 10)} />
      </div>
    </div>
  );
}

export default Dashboard;
