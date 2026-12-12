import { Link } from 'react-router-dom';

function TransactionTable({ transactions }) {
  const getStatusBadge = (status) => {
    const statusClasses = {
      approved: 'bg-green-100 text-green-800',
      review: 'bg-yellow-100 text-yellow-800',
      blocked: 'bg-red-100 text-red-800',
    };
    return statusClasses[status] || 'bg-gray-100 text-gray-800';
  };

  const getStatusLabel = (status) => {
    const labels = {
      approved: 'Aprobado',
      review: 'Revisión',
      blocked: 'Bloqueado',
    };
    return labels[status] || status;
  };

  const getRiskLevel = (score) => {
    if (score < 30) return 'Bajo';
    if (score < 70) return 'Medio';
    return 'Alto';
  };

  return (
    <div className="overflow-x-auto">
      <table className="w-full text-sm">
        <thead className="bg-gray-100 border-b">
          <tr>
            <th className="px-4 py-3 text-left font-semibold text-gray-700">ID</th>
            <th className="px-4 py-3 text-left font-semibold text-gray-700">Importe</th>
            <th className="px-4 py-3 text-left font-semibold text-gray-700">Score</th>
            <th className="px-4 py-3 text-left font-semibold text-gray-700">Riesgo</th>
            <th className="px-4 py-3 text-left font-semibold text-gray-700">Estado</th>
            <th className="px-4 py-3 text-left font-semibold text-gray-700">Dispositivo</th>
            <th className="px-4 py-3 text-left font-semibold text-gray-700">Fecha</th>
            <th className="px-4 py-3 text-center font-semibold text-gray-700">Acción</th>
          </tr>
        </thead>
        <tbody className="divide-y">
          {transactions.map((transaction) => (
            <tr key={transaction.id} className="hover:bg-gray-50">
              <td className="px-4 py-3 font-medium text-gray-900">#{transaction.id}</td>
              <td className="px-4 py-3 text-gray-900">
                ${transaction.amount.toFixed(2)}
              </td>
              <td className="px-4 py-3">
                <span className="font-semibold text-gray-900">
                  {transaction.score}
                </span>
              </td>
              <td className="px-4 py-3 text-gray-900">
                {getRiskLevel(transaction.score)}
              </td>
              <td className="px-4 py-3">
                <span className={`px-3 py-1 rounded-full text-xs font-medium ${getStatusBadge(transaction.status)}`}>
                  {getStatusLabel(transaction.status)}
                </span>
              </td>
              <td className="px-4 py-3 text-gray-900">{transaction.device}</td>
              <td className="px-4 py-3 text-gray-900">{transaction.date}</td>
              <td className="px-4 py-3 text-center">
                <Link
                  to={`/casos/${transaction.id}`}
                  className="text-blue-600 hover:text-blue-800 font-medium"
                >
                  Ver
                </Link>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

export default TransactionTable;
