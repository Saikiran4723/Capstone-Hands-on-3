import React from 'react';
import type { RepeatedAlertDevice, LatestAlert } from './types';
import './AnalyticsCard.css';

interface AlertAnalyticsProps {
  totalAlerts: number;
  repeatedAlertDevices: RepeatedAlertDevice[];
  latestAlerts: LatestAlert[];
}

export const AlertAnalytics: React.FC<AlertAnalyticsProps> = ({
  totalAlerts,
  repeatedAlertDevices,
  latestAlerts,
}) => {
  const formatTimestamp = (timestamp: string) => {
    const date = new Date(timestamp);
    return date.toLocaleString();
  };

  if (totalAlerts === 0) {
    return (
      <div className="alert-analytics">
        <h3>Alert Analytics</h3>
        <p className="empty-state">No alerts recorded yet.</p>
      </div>
    );
  }

  return (
    <div className="alert-analytics">
      <h3>Alert Analytics</h3>

      <div className="alert-summary">
        <div className="alert-stat">
          <span className="stat-value">{totalAlerts}</span>
          <span className="stat-label">Total Alerts</span>
        </div>
        <div className="alert-stat">
          <span className="stat-value">{repeatedAlertDevices.length}</span>
          <span className="stat-label">Devices with Repeated Alerts</span>
        </div>
      </div>

      {repeatedAlertDevices.length > 0 && (
        <div className="repeated-alerts-section">
          <h4>Devices with Multiple Alerts</h4>
          <table className="repeated-alerts-table">
            <thead>
              <tr>
                <th>Device ID</th>
                <th>Name</th>
                <th>Type</th>
                <th>Status</th>
                <th>Alert Count</th>
              </tr>
            </thead>
            <tbody>
              {repeatedAlertDevices.map((device) => (
                <tr key={device.device_id}>
                  <td>{device.device_id}</td>
                  <td>{device.name}</td>
                  <td>{device.device_type}</td>
                  <td>
                    <span className={`status-badge ${device.status}`}>
                      {device.status}
                    </span>
                  </td>
                  <td className="alert-count">{device.alert_count}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {latestAlerts.length > 0 && (
        <div className="latest-alerts-section">
          <h4>Latest Alerts</h4>
          <div className="alerts-list">
            {latestAlerts.slice(0, 5).map((alert) => (
              <div key={alert.alert_id} className="alert-card">
                <div className="alert-header">
                  <span className="alert-device">{alert.device_name}</span>
                  <span className={`device-type-badge ${alert.device_type}`}>
                    {alert.device_type}
                  </span>
                  <span className={`status-badge ${alert.device_status}`}>
                    {alert.device_status}
                  </span>
                </div>
                <div className="alert-message">{alert.message}</div>
                <div className="alert-time">{formatTimestamp(alert.timestamp)}</div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};
