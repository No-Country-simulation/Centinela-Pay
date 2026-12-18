import React, { useState } from "react";
import "./App.css";

function App() {
  const [transactions] = useState([
    {
      id: "TXN001",
      amount: 1500,
      riskLevel: "low",
      status: "MANUAL_REVIEW",
      rules: ["High Amount", "New User"],
    },
    {
      id: "TXN002",
      amount: 50,
      riskLevel: "low",
      status: "MANUAL_REVIEW",
      rules: ["International Card"],
    },
    {
      id: "TXN003",
      amount: 5000,
      riskLevel: "high",
      status: "MANUAL_REVIEW",
      rules: ["Very High Amount", "Unusual Pattern", "Multiple Failed Attempts"],
    },
  ]);

  const calculateKPIs = () => {
    const lowRisk = transactions.filter((t) => t.riskLevel === "low").length;
    const mediumRisk = transactions.filter((t) => t.riskLevel === "medium").length;
    const highRisk = transactions.filter((t) => t.riskLevel === "high").length;

    return { lowRisk, mediumRisk, highRisk };
  };

  const kpis = calculateKPIs();

  const [selectedTransaction, setSelectedTransaction] = useState(null);

  return (
    <div className="dashboard">
      <h1>Centinela Pay - Risk Dashboard</h1>

      {/* KPIs Section */}
      <div className="kpis">
        <div className="kpi low">
          <h3>Low Risk (0-29)</h3>
          <p className="number">{kpis.lowRisk}</p>
        </div>
        <div className="kpi medium">
          <h3>Medium Risk (30-69)</h3>
          <p className="number">{kpis.mediumRisk}</p>
        </div>
        <div className="kpi high">
          <h3>High Risk (70-100)</h3>
          <p className="number">{kpis.highRisk}</p>
        </div>
      </div>

      {/* Transactions Table */}
      <div className="section">
        <h2>Transactions - Manual Review</h2>
        <table className="transactions-table">
          <thead>
            <tr>
              <th>Transaction ID</th>
              <th>Amount</th>
              <th>Risk Level</th>
              <th>Status</th>
              <th>Action</th>
            </tr>
          </thead>
          <tbody>
            {transactions.map((tx) => (
              <tr key={tx.id}>
                <td>{tx.id}</td>
                <td>${tx.amount}</td>
                <td>
                  <span className={`risk-badge ${tx.riskLevel}`}>
                    {tx.riskLevel.toUpperCase()}
                  </span>
                </td>
                <td>{tx.status}</td>
                <td>
                  <button onClick={() => setSelectedTransaction(tx)}>
                    View Rules
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Rules Detail */}
      {selectedTransaction && (
        <div className="section">
          <h2>Rules Activated - {selectedTransaction.id}</h2>
          <div className="rules-container">
            {selectedTransaction.rules.map((rule, index) => (
              <div key={index} className="rule-item">
                <span className="rule-dot">•</span>
                <span>{rule}</span>
              </div>
            ))}
          </div>
          <button
            className="close-btn"
            onClick={() => setSelectedTransaction(null)}
          >
            Close
          </button>
        </div>
      )}
    </div>
  );
}

export default App;
