import { useState } from 'react';
import type { Device, DeviceType } from './types';
import { deviceService } from './api';
import './DeviceRegistrationForm.css';

interface DeviceRegistrationFormProps {
  onSuccess: (newDevice: Device) => void;
  onClose: () => void;
}

export function DeviceRegistrationForm({
  onSuccess,
  onClose,
}: DeviceRegistrationFormProps) {
  const [formData, setFormData] = useState({
    device_id: '',
    name: '',
    device_type: 'router' as DeviceType,
    ip_address: '',
    status: 'online' as 'online' | 'offline',
  });

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [fieldErrors, setFieldErrors] = useState<Record<string, string>>({});

  const validateForm = (): boolean => {
    const errors: Record<string, string> = {};

    if (!formData.device_id.trim()) {
      errors.device_id = 'Device ID is required';
    }
    if (!formData.name.trim()) {
      errors.name = 'Device name is required';
    }
    if (!formData.ip_address.trim()) {
      errors.ip_address = 'IP address is required';
    } else if (
      !/^(\d{1,3}\.){3}\d{1,3}$/.test(formData.ip_address)
    ) {
      errors.ip_address = 'Invalid IP address format';
    }

    setFieldErrors(errors);
    return Object.keys(errors).length === 0;
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!validateForm()) {
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const newDevice = await deviceService.registerDevice(formData);
      onSuccess(newDevice);
      setFormData({
        device_id: '',
        name: '',
        device_type: 'router',
        ip_address: '',
        status: 'online',
      });
      setFieldErrors({});
      // Close form after a brief delay to show success
      setTimeout(onClose, 500);
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Unknown error';
      
      // Check if it's a 409 Conflict (duplicate) error
      if (message.includes('409')) {
        setError(
          `Device with ID "${formData.device_id}" already exists. Use a unique device ID.`
        );
      } else if (message.includes('422')) {
        setError(
          'Validation error. Please check all fields are correctly formatted.'
        );
      } else if (message.includes('Network')) {
        setError(
          'Network error. Please check if the backend server is running.'
        );
      } else {
        setError(message);
      }
      console.error('Error registering device:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleChange = (
    e: React.ChangeEvent<
      HTMLInputElement | HTMLSelectElement | HTMLTextAreaElement
    >
  ) => {
    const { name, value } = e.target;
    setFormData((prev) => ({
      ...prev,
      [name]: value,
    }));
    // Clear field error when user starts typing
    if (fieldErrors[name]) {
      setFieldErrors((prev) => ({
        ...prev,
        [name]: '',
      }));
    }
  };

  return (
    <div className="registration-modal-overlay" onClick={onClose}>
      <div
        className="registration-modal"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="modal-header">
          <h2>Register New Device</h2>
          <button
            type="button"
            className="close-button"
            onClick={onClose}
            aria-label="Close form"
          >
            ✕
          </button>
        </div>

        <form onSubmit={handleSubmit} className="registration-form">
          {error && (
            <div className="form-error">
              <p>{error}</p>
            </div>
          )}

          <div className="form-group">
            <label htmlFor="device_id">Device ID *</label>
            <input
              type="text"
              id="device_id"
              name="device_id"
              value={formData.device_id}
              onChange={handleChange}
              placeholder="e.g., RTR-001, SW-02"
              disabled={loading}
              className={fieldErrors.device_id ? 'error' : ''}
            />
            {fieldErrors.device_id && (
              <span className="field-error">{fieldErrors.device_id}</span>
            )}
          </div>

          <div className="form-group">
            <label htmlFor="name">Device Name *</label>
            <input
              type="text"
              id="name"
              name="name"
              value={formData.name}
              onChange={handleChange}
              placeholder="e.g., Main Router, Floor 2 Switch"
              disabled={loading}
              className={fieldErrors.name ? 'error' : ''}
            />
            {fieldErrors.name && (
              <span className="field-error">{fieldErrors.name}</span>
            )}
          </div>

          <div className="form-row">
            <div className="form-group">
              <label htmlFor="device_type">Device Type *</label>
              <select
                id="device_type"
                name="device_type"
                value={formData.device_type}
                onChange={handleChange}
                disabled={loading}
              >
                <option value="router">Router</option>
                <option value="switch">Switch</option>
                <option value="server">Server</option>
              </select>
            </div>

            <div className="form-group">
              <label htmlFor="status">Initial Status</label>
              <select
                id="status"
                name="status"
                value={formData.status}
                onChange={handleChange}
                disabled={loading}
              >
                <option value="online">Online</option>
                <option value="offline">Offline</option>
              </select>
            </div>
          </div>

          <div className="form-group">
            <label htmlFor="ip_address">IP Address *</label>
            <input
              type="text"
              id="ip_address"
              name="ip_address"
              value={formData.ip_address}
              onChange={handleChange}
              placeholder="e.g., 192.168.1.1"
              disabled={loading}
              className={fieldErrors.ip_address ? 'error' : ''}
            />
            {fieldErrors.ip_address && (
              <span className="field-error">{fieldErrors.ip_address}</span>
            )}
          </div>

          <div className="form-actions">
            <button
              type="button"
              className="button button-secondary"
              onClick={onClose}
              disabled={loading}
            >
              Cancel
            </button>
            <button
              type="submit"
              className="button button-primary"
              disabled={loading}
            >
              {loading ? 'Registering...' : 'Register Device'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
