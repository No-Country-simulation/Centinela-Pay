function RiskResult({ result }) {
  const getRiskLevel = (score) => {
    if (score < 30) return { level: 'Bajo', color: 'green' };
    if (score < 70) return { level: 'Medio', color: 'yellow' };
    return { level: 'Alto', color: 'red' };
  };

  const getRecommendation = (score) => {
    if (score < 30) return { text: 'APROBADO', color: 'green' };
    if (score < 70) return { text: 'REVISIÓN MANUAL', color: 'yellow' };
    return { text: 'BLOQUEADO', color: 'red' };
  };

  const risk = getRiskLevel(result.score);
  const recommendation = getRecommendation(result.score);

  const colorClasses = {
    green: 'bg-green-50 border-green-200 text-green-900',
    yellow: 'bg-yellow-50 border-yellow-200 text-yellow-900',
    red: 'bg-red-50 border-red-200 text-red-900',
  };

  const scoreColorClasses = {
    green: 'text-green-600',
    yellow: 'text-yellow-600',
    red: 'text-red-600',
  };

  const recommendationBgClasses = {
    green: 'bg-green-600',
    yellow: 'bg-yellow-600',
    red: 'bg-red-600',
  };

  return (
    <div className={`border rounded-lg p-6 ${colorClasses[risk.color]}`}>
      <h3 className="text-lg font-semibold mb-6">Resultado del Análisis</h3>

      {/* Score grande */}
      <div className="mb-6">
        <p className="text-sm font-medium opacity-75 mb-2">Score de Riesgo</p>
        <p className={`text-5xl font-bold ${scoreColorClasses[risk.color]}`}>
          {result.score}
        </p>
      </div>

      {/* Nivel de riesgo */}
      <div className="mb-6 p-4 bg-white bg-opacity-50 rounded-lg">
        <p className="text-sm font-medium opacity-75">Nivel de Riesgo</p>
        <p className="text-xl font-semibold">{risk.level}</p>
      </div>

      {/* Recomendación */}
      <div className="mb-6">
        <p
          className={`${recommendationBgClasses[recommendation.color]} text-white text-center py-3 rounded-lg font-bold text-lg`}
        >
          {recommendation.text}
        </p>
      </div>

      {/* Reglas activadas */}
      <div>
        <h4 className="font-semibold mb-4">Reglas Activadas</h4>
        {result.rules.length > 0 ? (
          <ul className="space-y-2">
            {result.rules.map((rule, index) => (
              <li
                key={index}
                className="p-3 bg-white bg-opacity-50 rounded-lg flex justify-between items-center"
              >
                <span className="font-medium">{rule.name}</span>
                <span className="font-bold text-sm">+{rule.points} pts</span>
              </li>
            ))}
          </ul>
        ) : (
          <p className="text-sm opacity-75">No se activaron reglas de riesgo</p>
        )}
      </div>

      {/* Datos de la transacción */}
      <div className="mt-6 pt-6 border-t border-current border-opacity-20">
        <h4 className="font-semibold mb-3 text-sm">Datos Enviados</h4>
        <dl className="space-y-2 text-sm">
          <div className="flex justify-between">
            <dt className="font-medium opacity-75">Importe:</dt>
            <dd className="font-semibold">${result.amount}</dd>
          </div>
          <div className="flex justify-between">
            <dt className="font-medium opacity-75">Dispositivo:</dt>
            <dd className="font-semibold">{result.deviceType}</dd>
          </div>
          <div className="flex justify-between">
            <dt className="font-medium opacity-75">Dirección:</dt>
            <dd className="font-semibold">{result.address || '—'}</dd>
          </div>
          <div className="flex justify-between">
            <dt className="font-medium opacity-75">Email:</dt>
            <dd className="font-semibold">{result.emailDomain || '—'}</dd>
          </div>
        </dl>
      </div>
    </div>
  );
}

export default RiskResult;
