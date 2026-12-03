export type DeviceType = 'router' | 'switch' | 'server';
export type DeviceStatus = 'online' | 'offline';

export interface Device {
  device_id: string;
  name: string;
  device_type: DeviceType;
  ip_address: string;
  status: DeviceStatus;
}

export interface DeviceSummary {
  total_devices: number;
  online_count: number;
  offline_count: number;
  device_types: DeviceType[];
}

export interface ApiError {
  detail: string | unknown[];
}

// Analytics types
export interface DeviceCountByTypeAndStatus {
  device_type: DeviceType;
  status: DeviceStatus;
  count: number;
}

export interface RepeatedAlertDevice {
  device_id: string;
  name: string;
  device_type: DeviceType;
  status: DeviceStatus;
  alert_count: number;
}

export interface LatestAlert {
  alert_id: number;
  device_id: string;
  device_name: string;
  device_type: DeviceType;
  device_status: DeviceStatus;
  message: string;
  timestamp: string;
}

export interface AlertCountPerDevice {
  device_id: string;
  alert_count: number;
}

export interface AnalyticsResponse {
  total_devices: number;
  online_devices: number;
  offline_devices: number;
  total_alerts: number;
  device_counts_by_type_and_status: DeviceCountByTypeAndStatus[];
  alert_counts_per_device: AlertCountPerDevice[];
  repeated_alert_devices: RepeatedAlertDevice[];
  latest_alerts: LatestAlert[];
}

