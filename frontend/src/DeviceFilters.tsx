import { useState } from 'react';
import type { DeviceType } from './types';
import './DeviceFilters.css';

interface DeviceFiltersProps {
  onSearch: (search: string) => void;
  onStatusChange: (status: string | null) => void;
  onTypeChange: (type: DeviceType | null) => void;
  onClearFilters: () => void;
  currentSearch: string;
  currentStatus: string | null;
  currentType: DeviceType | null;
}

export function DeviceFilters({
  onSearch,
  onStatusChange,
  onTypeChange,
  onClearFilters,
  currentSearch,
  currentStatus,
  currentType,
}: DeviceFiltersProps) {
  const [searchInput, setSearchInput] = useState(currentSearch);

  const handleSearchChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const value = e.target.value;
    setSearchInput(value);
    onSearch(value);
  };

  const handleStatusChange = (e: React.ChangeEvent<HTMLSelectElement>) => {
    const value = e.target.value || null;
    onStatusChange(value);
  };

  const handleTypeChange = (e: React.ChangeEvent<HTMLSelectElement>) => {
    const value = e.target.value || null;
    onTypeChange(value as DeviceType | null);
  };

  const isFiltered = searchInput || currentStatus || currentType;

  return (
    <div className="device-filters">
      <div className="filters-row">
        <div className="filter-group search-group">
          <label htmlFor="search">Search Devices</label>
          <input
            type="text"
            id="search"
            placeholder="Search by name or ID..."
            value={searchInput}
            onChange={handleSearchChange}
            className="search-input"
          />
        </div>

        <div className="filter-group">
          <label htmlFor="status-filter">Status</label>
          <select
            id="status-filter"
            value={currentStatus || ''}
            onChange={handleStatusChange}
            className="filter-select"
          >
            <option value="">All</option>
            <option value="online">Online</option>
            <option value="offline">Offline</option>
          </select>
        </div>

        <div className="filter-group">
          <label htmlFor="type-filter">Device Type</label>
          <select
            id="type-filter"
            value={currentType || ''}
            onChange={handleTypeChange}
            className="filter-select"
          >
            <option value="">All</option>
            <option value="router">Router</option>
            <option value="switch">Switch</option>
            <option value="server">Server</option>
          </select>
        </div>

        {isFiltered && (
          <div className="filter-actions">
            <button
              className="clear-filters-button"
              onClick={onClearFilters}
              title="Clear all filters"
            >
              Clear Filters
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
