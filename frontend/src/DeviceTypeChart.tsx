import React from 'react';
import type { DeviceCountByTypeAndStatus, DeviceType } from './types';
import './AnalyticsCard.css';

interface DeviceTypeChartProps {
  data: DeviceCountByTypeAndStatus[];
}

export const DeviceTypeChart: React.FC<DeviceTypeChartProps> = ({ data }) => {
  // Group by device type
  const groupedByType = new Map<DeviceType, { online: number; offline: number }>();

  const types: DeviceType[] = ['router', 'switch', 'server'];
  for (const type of types) {
    groupedByType.set(type, { online: 0, offline: 0 });
  }

  for (const item of data) {
    const current = groupedByType.get(item.device_type) || { online: 0, offline: 0 };
    if (item.status === 'online') {
      current.online += item.count;
    } else {
      current.offline += item.count;
    }
    groupedByType.set(item.device_type, current);
  }

  return (
    <div className="chart-container">
      <h3>Device Type Status Distribution</h3>
      <div className="type-bars">
        {Array.from(groupedByType.entries()).map(([type, counts]) => {
          const total = counts.online + counts.offline;
          const onlinePercent = total > 0 ? (counts.online / total) * 100 : 0;
          const offlinePercent = 100 - onlinePercent;

          return (
            <div key={type} className="type-bar-row">
              <div className="type-label">{type.charAt(0).toUpperCase() + type.slice(1)}</div>
              <div className="stacked-bar">
                <div
                  className="bar-segment online"
                  style={{ width: `${onlinePercent}%` }}
                  title={`Online: ${counts.online}`}
                >
                  {counts.online > 0 && <span className="bar-label">{counts.online}</span>}
                </div>
                <div
                  className="bar-segment offline"
                  style={{ width: `${offlinePercent}%` }}
                  title={`Offline: ${counts.offline}`}
                >
                  {counts.offline > 0 && <span className="bar-label">{counts.offline}</span>}
                </div>
              </div>
              <div className="type-total">({total})</div>
            </div>
          );
        })}
      </div>
    </div>
  );
};
