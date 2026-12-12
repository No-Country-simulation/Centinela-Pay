import { useState } from 'react';
import RiskResult from '../components/RiskResult';

function Analizar() {
  const [formData, setFormData] = useState({
    amount: '',
    deviceType: 'Desktop',
    address: '',
    emailDomain: '',
    cardHash: '',
  });

  const [result, setResult] = useState(null);
  const [isLoading, setIsLoading] = useState(false);

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData((prev) => ({
      ...prev,
      [name]: value,
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setIsLoading(true);

    // Simulamos una llamada al backend
    setTimeout(() => {
      const score = Math.floor(Math.random() * 100);
      const rules = [];

      if (parseInt(formData.amount) > 3000) {
        rules.push({ name: 'Importe inusual', points: 30 });
      }
      if (formData.deviceType === 'Mobile') {
        rules.push({ name: 'Dispositivo nuevo', points: 20 });
      }
      if (!formData.emailDomain) {
        rules.push({ name: 'Correo no validado', points: 10 });
      }

      setResult({
        score,
        amount: formData.amount,
        deviceType: formData.deviceType,
        address: formData.address,
        emailDomain: formData.emailDomain,
        rules,
      });
      setIsLoading(false);
    }, 1000);
  };

  return (
    <div className="space-y-8">
      <h2 className="text-3xl font-bold text-gray-900">Analizar Transacción</h2>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* Formulario */}
        <div className="bg-white rounded-lg shadow-md p-6">
          <h3 className="text-xl font-semibold text-gray-900 mb-6">Datos de la Transacción</h3>
          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Importe ($)
              </label>
              <input
                type="number"
                name="amount"
                value={formData.amount}
                onChange={handleInputChange}
                placeholder="0.00"
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                step="0.01"
                required
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Tipo de Dispositivo
              </label>
              <select
                name="deviceType"
                value={formData.deviceType}
                onChange={handleInputChange}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
              >
                <option value="Desktop">Desktop</option>
                <option value="Mobile">Mobile</option>
                <option value="Tablet">Tablet</option>
              </select>
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Dirección
              </label>
              <input
                type="text"
                name="address"
                value={formData.address}
                onChange={handleInputChange}
                placeholder="Ej: Calle Principal 123"
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Dominio de Email
              </label>
              <input
                type="text"
                name="emailDomain"
                value={formData.emailDomain}
                onChange={handleInputChange}
                placeholder="Ej: gmail.com"
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Hash de Tarjeta
              </label>
              <input
                type="text"
                name="cardHash"
                value={formData.cardHash}
                onChange={handleInputChange}
                placeholder="Ej: abc123def456"
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>

            <button
              type="submit"
              disabled={isLoading}
              className="w-full bg-blue-600 text-white py-2 rounded-lg hover:bg-blue-700 transition disabled:bg-gray-400 font-medium"
            >
              {isLoading ? 'Analizando...' : 'Evaluar Riesgo'}
            </button>
          </form>
        </div>

        {/* Resultado */}
        {result && (
          <div>
            <RiskResult result={result} />
          </div>
        )}

        {!result && (
          <div className="bg-blue-50 border border-blue-200 rounded-lg p-6 h-fit">
            <p className="text-blue-900 text-sm">
              Completa el formulario y haz clic en "Evaluar Riesgo" para ver el análisis
              de la transacción.
            </p>
          </div>
        )}
      </div>
    </div>
  );
}

export default Analizar;
