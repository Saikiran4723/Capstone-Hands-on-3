import { useEffect, useState } from 'react';
import type { Device, DeviceSummary, DeviceType, AnalyticsResponse } from './types';
import { deviceService } from './api';
import { DeviceRegistrationForm } from './DeviceRegistrationForm';
import { DeviceFilters } from './DeviceFilters';
import { DeviceTypeChart } from './DeviceTypeChart';
import { AlertAnalytics } from './AlertAnalytics';
import './App.css';

function App() {
  const [allDevices, setAllDevices] = useState<Device[]>([]);
  const [filteredDevices, setFilteredDevices] = useState<Device[]>([]);
  const [summary, setSummary] = useState<DeviceSummary | null>(null);
  const [analytics, setAnalytics] = useState<AnalyticsResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [showRegistrationForm, setShowRegistrationForm] = useState(false);
  const [successMessage, setSuccessMessage] = useState<string | null>(null);

  // Filter state
  const [searchQuery, setSearchQuery] = useState('');
  const [statusFilter, setStatusFilter] = useState<string | null>(null);
  const [typeFilter, setTypeFilter] = useState<DeviceType | null>(null);

  const fetchDevices = async (
    search: string = '',
    status: string | null = null,
    type: DeviceType | null = null
  ) => {
    try {
      setLoading(true);
      setError(null);

      // Always fetch ALL devices for summary (unfiltered)
      const allDevicesData = await deviceService.getDevices();
      setAllDevices(allDevicesData);

      // Calculate summary from ALL devices (not filtered)
      const online = allDevicesData.filter((d) => d.status === 'online').length;
      const offline = allDevicesData.filter((d) => d.status === 'offline').length;
      const types = Array.from(
        new Set(allDevicesData.map((d) => d.device_type))
      ) as Array<'router' | 'switch' | 'server'>;

      setSummary({
        total_devices: allDevicesData.length,
        online_count: online,
        offline_count: offline,
        device_types: types,
      });

      // Then fetch filtered devices if any filters are applied
      if (search || status || type) {
        const filteredData = await deviceService.getDevices(search, status, type);
        setFilteredDevices(filteredData);
      } else {
        setFilteredDevices(allDevicesData);
      }
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Unknown error';
      setError(message);
      console.error('Error fetching devices:', err);
    } finally {
      setLoading(false);
    }
  };

  const fetchAnalytics = async () => {
    try {
      const analyticsData = await deviceService.getAnalytics();
      setAnalytics(analyticsData);
    } catch (err) {
      console.error('Error fetching analytics:', err);
    }
  };

  useEffect(() => {
    fetchDevices();
    fetchAnalytics();
  }, []);

  const handleSearch = (search: string) => {
    setSearchQuery(search);
    fetchDevices(search, statusFilter, typeFilter);
  };

  const handleStatusChange = (status: string | null) => {
    setStatusFilter(status);
    fetchDevices(searchQuery, status, typeFilter);
  };

  const handleTypeChange = (type: DeviceType | null) => {
    setTypeFilter(type);
    fetchDevices(searchQuery, statusFilter, type);
  };

  const handleClearFilters = () => {
    setSearchQuery('');
    setStatusFilter(null);
    setTypeFilter(null);
    fetchDevices('', null, null);
  };

  const handleRegistrationSuccess = (newDevice: Device) => {
    // Add new device to both lists
    setAllDevices((prev) => [newDevice, ...prev]);
    setFilteredDevices((prev) => [newDevice, ...prev]);

    // Update summary
    const updatedDevices = [newDevice, ...allDevices];
    const online = updatedDevices.filter((d) => d.status === 'online').length;
    const offline = updatedDevices.filter((d) => d.status === 'offline').length;
    const types = Array.from(
      new Set(updatedDevices.map((d) => d.device_type))
    ) as Array<'router' | 'switch' | 'server'>;

    setSummary({
      total_devices: updatedDevices.length,
      online_count: online,
      offline_count: offline,
      device_types: types,
    });

    setShowRegistrationForm(false);

    // Show success message and refresh analytics
    setSuccessMessage(
      `Device "${newDevice.name}" (${newDevice.device_id}) registered successfully!`
    );
    setTimeout(() => setSuccessMessage(null), 4000);

    // Refresh analytics to reflect new device
    fetchAnalytics();
  };

  return (
    <div className="container">
      <header>
        <div className="header-content">
          <div>
            <h1>🌐 NetPulse</h1>
            <p>Network Device Inventory Dashboard</p>
          </div>
          <button
            className="add-device-button"
            onClick={() => setShowRegistrationForm(true)}
            title="Register a new device"
          >
            + Add Device
          </button>
        </div>
      </header>

      {error && (
        <div className="error-banner">
          <p>Error: {error}</p>
        </div>
      )}

      {successMessage && (
        <div className="success-banner">
          <p>✓ {successMessage}</p>
        </div>
      )}

      {loading ? (
        <div className="loading">
          <p>Loading devices...</p>
        </div>
      ) : (
        <>
          <section className="summary-cards">
            <div className="card total">
              <div className="card-value">{summary?.total_devices || 0}</div>
              <div className="card-label">Total Devices</div>
            </div>
            <div className="card online">
              <div className="card-value">{summary?.online_count || 0}</div>
              <div className="card-label">Online</div>
            </div>
            <div className="card offline">
              <div className="card-value">{summary?.offline_count || 0}</div>
              <div className="card-label">Offline</div>
            </div>
          </section>

          {analytics && (
            <section className="analytics-section">
              <h2>Device Analytics</h2>
              {analytics.device_counts_by_type_and_status.length > 0 && (
                <DeviceTypeChart data={analytics.device_counts_by_type_and_status} />
              )}
              <AlertAnalytics
                totalAlerts={analytics.total_alerts}
                repeatedAlertDevices={analytics.repeated_alert_devices}
                latestAlerts={analytics.latest_alerts}
              />
            </section>
          )}

          <section className="devices-section">
            <h2>Device Inventory</h2>

            <DeviceFilters
              currentSearch={searchQuery}
              currentStatus={statusFilter}
              currentType={typeFilter}
              onSearch={handleSearch}
              onStatusChange={handleStatusChange}
              onTypeChange={handleTypeChange}
              onClearFilters={handleClearFilters}
            />

            {filteredDevices.length === 0 ? (
              <div className="empty-state">
                {allDevices.length === 0 ? (
                  <>
                    <p>No devices found</p>
                    <button
                      className="empty-state-button"
                      onClick={() => setShowRegistrationForm(true)}
                    >
                      Register your first device
                    </button>
                  </>
                ) : (
                  <>
                    <p>No devices match your filters</p>
                    <button
                      className="empty-state-button"
                      onClick={handleClearFilters}
                    >
                      Clear Filters
                    </button>
                  </>
                )}
              </div>
            ) : (
              <table className="devices-table">
                <thead>
                  <tr>
                    <th>Device ID</th>
                    <th>Name</th>
                    <th>Type</th>
                    <th>IP Address</th>
                    <th>Status</th>
                  </tr>
                </thead>
                <tbody>
                  {filteredDevices.map((device) => (
                    <tr key={device.device_id}>
                      <td className="device-id">{device.device_id}</td>
                      <td>{device.name}</td>
                      <td className="device-type">{device.device_type}</td>
                      <td className="ip-address">{device.ip_address}</td>
                      <td>
                        <span
                          className={`status-badge status-${device.status}`}
                        >
                          {device.status}
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </section>
        </>
      )}

      {showRegistrationForm && (
        <DeviceRegistrationForm
          onSuccess={handleRegistrationSuccess}
          onClose={() => setShowRegistrationForm(false)}
        />
      )}
    </div>
  );
}

export default App;

