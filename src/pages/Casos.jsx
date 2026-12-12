import { useState } from 'react';
import TransactionTable from '../components/TransactionTable';

function Casos() {
  const [currentPage, setCurrentPage] = useState(1);
  const [filterStatus, setFilterStatus] = useState('all');

  const allTransactions = [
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
    {
      id: 6,
      amount: 450.00,
      score: 10,
      status: 'approved',
      date: '2024-12-10',
      device: 'Desktop',
    },
    {
      id: 7,
      amount: 7500.00,
      score: 92,
      status: 'blocked',
      date: '2024-12-10',
      device: 'Mobile',
    },
    {
      id: 8,
      amount: 1200.00,
      score: 35,
      status: 'review',
      date: '2024-12-09',
      device: 'Desktop',
    },
  ];

  const filteredTransactions =
    filterStatus === 'all'
      ? allTransactions
      : allTransactions.filter((t) => t.status === filterStatus);

  const itemsPerPage = 10;
  const totalPages = Math.ceil(filteredTransactions.length / itemsPerPage);
  const startIndex = (currentPage - 1) * itemsPerPage;
  const displayedTransactions = filteredTransactions.slice(
    startIndex,
    startIndex + itemsPerPage
  );

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h2 className="text-3xl font-bold text-gray-900">Casos Analizados</h2>
        <p className="text-gray-600 text-sm">
          Total: {filteredTransactions.length} transacciones
        </p>
      </div>

      {/* Filtros */}
      <div className="bg-white rounded-lg shadow-md p-4">
        <label className="text-sm font-medium text-gray-700 mr-4">Filtrar por:</label>
        <select
          value={filterStatus}
          onChange={(e) => {
            setFilterStatus(e.target.value);
            setCurrentPage(1);
          }}
          className="px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
        >
          <option value="all">Todos</option>
          <option value="approved">Aprobados</option>
          <option value="review">En Revisión</option>
          <option value="blocked">Bloqueados</option>
        </select>
      </div>

      {/* Tabla */}
      <div className="bg-white rounded-lg shadow-md p-6">
        {displayedTransactions.length > 0 ? (
          <>
            <TransactionTable transactions={displayedTransactions} />
            {/* Paginación */}
            {totalPages > 1 && (
              <div className="flex justify-center gap-2 mt-6">
                <button
                  onClick={() => setCurrentPage(Math.max(1, currentPage - 1))}
                  disabled={currentPage === 1}
                  className="px-4 py-2 border border-gray-300 rounded-lg hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  Anterior
                </button>
                {Array.from({ length: totalPages }, (_, i) => i + 1).map((page) => (
                  <button
                    key={page}
                    onClick={() => setCurrentPage(page)}
                    className={`px-4 py-2 rounded-lg ${
                      currentPage === page
                        ? 'bg-blue-600 text-white'
                        : 'border border-gray-300 hover:bg-gray-50'
                    }`}
                  >
                    {page}
                  </button>
                ))}
                <button
                  onClick={() => setCurrentPage(Math.min(totalPages, currentPage + 1))}
                  disabled={currentPage === totalPages}
                  className="px-4 py-2 border border-gray-300 rounded-lg hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  Siguiente
                </button>
              </div>
            )}
          </>
        ) : (
          <p className="text-center text-gray-600">No hay transacciones para mostrar</p>
        )}
      </div>
    </div>
  );
}

export default Casos;
