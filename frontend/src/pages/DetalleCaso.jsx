import { useParams, useNavigate } from 'react-router-dom';

function DetalleCaso() {
  const { id } = useParams();
  const navigate = useNavigate();

  // Datos simulados de una transacción específica
  const transaction = {
    id: parseInt(id),
    amount: 2500.00,
    score: 65,
    status: 'review',
    date: '2024-12-12 14:30:00',
    device: 'Mobile',
    address: 'Calle Principal 123',
    emailDomain: 'gmail.com',
    cardHash: 'abc123def456xxx',
    rules: [
      {
        code: 'UNUSUAL_AMOUNT',
        name: 'Importe inusual',
        points: 30,
        reason: 'El importe es 3.2 desviaciones estándar por encima del promedio',
        observed: '$2500.00',
        baseline: '$800.00 (promedio)',
      },
      {
        code: 'NEW_DEVICE',
        name: 'Dispositivo nuevo',
        points: 20,
        reason: 'El dispositivo Mobile no aparece en el historial anterior',
        observed: 'Mobile',
        baseline: 'Desktop (histórico)',
      },
      {
        code: 'NEW_EMAIL',
        name: 'Email nuevo',
        points: 10,
        reason: 'El dominio gmail.com no se había usado antes',
        observed: 'gmail.com',
        baseline: 'hotmail.com (histórico)',
      },
    ],
  };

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
    if (score < 30) return { level: 'Bajo', color: 'green' };
    if (score < 70) return { level: 'Medio', color: 'yellow' };
    return { level: 'Alto', color: 'red' };
  };

  const risk = getRiskLevel(transaction.score);
  const scoreColorClasses = {
    green: 'text-green-600',
    yellow: 'text-yellow-600',
    red: 'text-red-600',
  };

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <div>
          <h2 className="text-3xl font-bold text-gray-900">Detalle de Caso</h2>
          <p className="text-gray-600 text-sm mt-1">Transacción #{transaction.id}</p>
        </div>
        <button
          onClick={() => navigate('/casos')}
          className="text-blue-600 hover:text-blue-800 font-medium"
        >
          ← Volver a Casos
        </button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Información principal */}
        <div className="lg:col-span-2 space-y-6">
          {/* Resumen */}
          <div className="bg-white rounded-lg shadow-md p-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-6">Resumen</h3>
            <div className="grid grid-cols-2 gap-6">
              <div>
                <p className="text-sm font-medium text-gray-500 mb-1">Importe</p>
                <p className="text-2xl font-bold text-gray-900">
                  ${transaction.amount.toFixed(2)}
                </p>
              </div>
              <div>
                <p className="text-sm font-medium text-gray-500 mb-1">Fecha y Hora</p>
                <p className="text-sm font-semibold text-gray-900">{transaction.date}</p>
              </div>
              <div>
                <p className="text-sm font-medium text-gray-500 mb-1">Score de Riesgo</p>
                <p className={`text-2xl font-bold ${scoreColorClasses[risk.color]}`}>
                  {transaction.score}
                </p>
              </div>
              <div>
                <p className="text-sm font-medium text-gray-500 mb-1">Dispositivo</p>
                <p className="text-sm font-semibold text-gray-900">{transaction.device}</p>
              </div>
            </div>
          </div>

          {/* Datos de la transacción */}
          <div className="bg-white rounded-lg shadow-md p-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-6">Datos de la Transacción</h3>
            <dl className="space-y-4">
              <div className="grid grid-cols-2">
                <dt className="text-sm font-medium text-gray-600">Dirección</dt>
                <dd className="text-sm font-semibold text-gray-900">{transaction.address}</dd>
              </div>
              <div className="grid grid-cols-2">
                <dt className="text-sm font-medium text-gray-600">Dominio Email</dt>
                <dd className="text-sm font-semibold text-gray-900">
                  {transaction.emailDomain}
                </dd>
              </div>
              <div className="grid grid-cols-2">
                <dt className="text-sm font-medium text-gray-600">Hash de Tarjeta</dt>
                <dd className="font-mono text-xs text-gray-900 break-all">
                  {transaction.cardHash}
                </dd>
              </div>
            </dl>
          </div>

          {/* Reglas activadas */}
          <div className="bg-white rounded-lg shadow-md p-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-6">Reglas Activadas</h3>
            <div className="space-y-4">
              {transaction.rules.map((rule, index) => (
                <div key={index} className="border border-gray-200 rounded-lg p-4">
                  <div className="flex justify-between items-start mb-3">
                    <div>
                      <p className="font-semibold text-gray-900">{rule.name}</p>
                      <p className="text-xs text-gray-600 mt-1">{rule.code}</p>
                    </div>
                    <span className="bg-blue-100 text-blue-800 text-sm font-bold px-3 py-1 rounded">
                      +{rule.points} pts
                    </span>
                  </div>
                  <p className="text-sm text-gray-700 mb-3">{rule.reason}</p>
                  <div className="grid grid-cols-2 gap-4 text-xs">
                    <div>
                      <p className="font-medium text-gray-600 mb-1">Valor Observado</p>
                      <p className="text-gray-900 font-semibold">{rule.observed}</p>
                    </div>
                    <div>
                      <p className="font-medium text-gray-600 mb-1">Valor de Referencia</p>
                      <p className="text-gray-900 font-semibold">{rule.baseline}</p>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Panel lateral */}
        <div className="space-y-6">
          {/* Estado actual */}
          <div className="bg-white rounded-lg shadow-md p-6">
            <h4 className="text-sm font-semibold text-gray-700 mb-4">Estado Actual</h4>
            <span
              className={`inline-block px-4 py-2 rounded-full text-sm font-semibold ${getStatusBadge(
                transaction.status
              )}`}
            >
              {getStatusLabel(transaction.status)}
            </span>
            <p className="text-xs text-gray-600 mt-4">
              Esta transacción está en estado de revisión manual según el análisis de
              riesgo.
            </p>
          </div>

          {/* Nivel de riesgo */}
          <div
            className={`rounded-lg shadow-md p-6 ${
              risk.color === 'green'
                ? 'bg-green-50 border border-green-200'
                : risk.color === 'yellow'
                  ? 'bg-yellow-50 border border-yellow-200'
                  : 'bg-red-50 border border-red-200'
            }`}
          >
            <h4 className="text-sm font-semibold text-gray-700 mb-3">Nivel de Riesgo</h4>
            <p
              className={`text-3xl font-bold mb-2 ${
                risk.color === 'green'
                  ? 'text-green-600'
                  : risk.color === 'yellow'
                    ? 'text-yellow-600'
                    : 'text-red-600'
              }`}
            >
              {risk.level}
            </p>
            <p className="text-xs text-gray-700">
              {risk.level === 'Bajo'
                ? 'Transacción con bajo riesgo detectado'
                : risk.level === 'Medio'
                  ? 'Se recomienda revisar esta transacción'
                  : 'Se recomienda bloquear esta transacción'}
            </p>
          </div>

          {/* Acciones */}
          <div className="bg-white rounded-lg shadow-md p-6">
            <h4 className="text-sm font-semibold text-gray-700 mb-4">Acciones</h4>
            <div className="space-y-2">
              <button className="w-full px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 transition text-sm font-medium">
                Aprobar
              </button>
              <button className="w-full px-4 py-2 bg-yellow-600 text-white rounded-lg hover:bg-yellow-700 transition text-sm font-medium">
                Marcar para Revisión
              </button>
              <button className="w-full px-4 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700 transition text-sm font-medium">
                Bloquear
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

export default DetalleCaso;
