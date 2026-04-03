import React, { useState, useEffect } from 'react';

const SecurityFeed = () => {
  const [logs, setLogs] = useState([]);

  // Simulate receiving real-time logs from Kafka/FastAPI
  useEffect(() => {
    const socket = new WebSocket('ws://localhost:8000/ws/security-logs');
    socket.onmessage = (event) => {
      const newLog = JSON.parse(event.data);
      setLogs(prev => [newLog, ...prev].slice(0, 10)); // Keep last 10 logs
    };
  }, []);

  return (
    <div className="p-6 bg-gray-900 text-white rounded-lg">
      <h2 className="text-xl font-bold mb-4">HBDS Real-Time Mitigation Feed</h2>
      <table className="w-full text-left">
        <thead>
          <tr className="border-b border-gray-700">
            <th>IP Source</th>
            <th>Endpoint</th>
            <th>Threat Score</th>
            <th>Action</th>
          </tr>
        </thead>
        <tbody>
          {logs.map((log, index) => (
            <tr key={index} className="border-b border-gray-800">
              <td>{log.ip}</td>
              <td>{log.path}</td>
              <td className={log.score > 0.7 ? 'text-red-500' : 'text-green-500'}>
                {log.score.toFixed(2)}
              </td>
              <td>
                <span className={`px-2 py-1 rounded text-xs ${
                  log.action === 'BLOCK' ? 'bg-red-600' : 'bg-green-600'
                }`}>
                  {log.action}
                </span>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
};

export default SecurityFeed;