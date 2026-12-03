import type { Device, DeviceSummary, DeviceType, AnalyticsResponse } from './types';

const API_BASE_URL = '/';

interface DeviceCreateRequest {
  device_id: string;
  name: string;
  device_type: DeviceType;
  ip_address: string;
  status: 'online' | 'offline';
}

export const deviceService = {
  async getDevices(
    search?: string,
    status?: string | null,
    device_type?: DeviceType | null
  ): Promise<Device[]> {
    const params = new URLSearchParams();

    if (search && search.trim()) {
      params.append('search', search.trim());
    }
    if (status) {
      params.append('status', status);
    }
    if (device_type) {
      params.append('device_type', device_type);
    }

    const queryString = params.toString();
    const url =
      queryString.length > 0
        ? `${API_BASE_URL}devices?${queryString}`
        : `${API_BASE_URL}devices`;

    const response = await fetch(url);
    if (!response.ok) {
      throw new Error(`Failed to fetch devices: ${response.statusText}`);
    }
    return response.json();
  },

  async getDeviceSummary(): Promise<DeviceSummary> {
    const response = await fetch(`${API_BASE_URL}devices/summary`);
    if (!response.ok) {
      throw new Error(`Failed to fetch device summary: ${response.statusText}`);
    }
    return response.json();
  },

  async getHealth(): Promise<{ status: string }> {
    const response = await fetch(`${API_BASE_URL}health`);
    if (!response.ok) {
      throw new Error(`Failed to fetch health: ${response.statusText}`);
    }
    return response.json();
  },

  async registerDevice(deviceData: DeviceCreateRequest): Promise<Device> {
    const response = await fetch(`${API_BASE_URL}devices`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(deviceData),
    });

    if (!response.ok) {
      const statusText = response.statusText;
      if (response.status === 409) {
        throw new Error(`409: Device already exists`);
      } else if (response.status === 422) {
        throw new Error(`422: Validation error`);
      } else {
        throw new Error(
          `Failed to register device: ${statusText} (${response.status})`
        );
      }
    }

    return response.json();
  },

  async getAnalytics(): Promise<AnalyticsResponse> {
    const response = await fetch(`${API_BASE_URL}analytics/devices`);
    if (!response.ok) {
      throw new Error(`Failed to fetch analytics: ${response.statusText}`);
    }
    return response.json();
  },
};
