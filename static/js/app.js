// NVE Hydro Plant Web App JavaScript

let allStations = [];
let filteredStations = [];

// Initialize the app
document.addEventListener('DOMContentLoaded', function() {
    loadFilterOptions().then(() => {
        loadStations();
        loadOwnerAnalytics();
    });
});

// Load filter options from API
async function loadFilterOptions() {
    try {
        const response = await fetch('/api/filter-options');
        const data = await response.json();
        
        if (data.success) {
            populateSelectOptions('countyFilter', data.counties);
            populateSelectOptions('ownerFilter', data.owners);
            populateSelectOptions('regulationFilter', data.regulation_types);
            populateSelectOptions('priceAreaFilter', data.price_areas);
        }
        
        return data.success;
    } catch (error) {
        console.error('Error loading filter options:', error);
        return false;
    }
}

// Populate select options
function populateSelectOptions(selectId, options) {
    const select = document.getElementById(selectId);
    // Clear existing options except first
    while (select.children.length > 1) {
        select.removeChild(select.lastChild);
    }
    
    options.forEach(option => {
        const optionElement = document.createElement('option');
        optionElement.value = option;
        optionElement.textContent = option;
        select.appendChild(optionElement);
    });
}

// Load all stations from API
async function loadStations() {
    showLoading();
    
    try {
        const response = await fetch('/api/stations');
        const data = await response.json();
        
        if (data.success) {
            allStations = data.data;
            filteredStations = [...allStations];
            displayStations(filteredStations);
            updateStatistics(filteredStations);
            updateLastUpdated(data.timestamp);
            hideLoading();
            
            // Auto-apply any selected filters
            autoApplyFilters();
        } else {
            showError('Failed to load stations: ' + data.error);
        }
    } catch (error) {
        showError('Error loading stations: ' + error.message);
    }
}

// Auto-apply filters if any are selected
async function autoApplyFilters() {
    const hasFilters = document.getElementById('minGwh').value ||
                      document.getElementById('maxGwh').value ||
                      document.getElementById('countyFilter').value ||
                      document.getElementById('ownerFilter').value ||
                      document.getElementById('regulationFilter').value ||
                      document.getElementById('priceAreaFilter').value ||
                      document.getElementById('ownerProductionFilter').value;
    
    if (hasFilters) {
        await applyFilters();
    }
}

// Apply filters
async function applyFilters() {
    showLoading();
    
    const minGwh = document.getElementById('minGwh').value;
    const maxGwh = document.getElementById('maxGwh').value;
    const county = document.getElementById('countyFilter').value;
    const owner = document.getElementById('ownerFilter').value;
    const regulationType = document.getElementById('regulationFilter').value;
    const priceArea = document.getElementById('priceAreaFilter').value;
    const ownerProductionRange = document.getElementById('ownerProductionFilter').value;
    
    // Build query parameters
    const params = new URLSearchParams();
    if (minGwh) params.append('min_gwh', minGwh);
    if (maxGwh) params.append('max_gwh', maxGwh);
    if (county) params.append('county', county);
    if (owner) params.append('owner', owner);
    if (regulationType) params.append('regulation_type', regulationType);
    if (priceArea) params.append('price_area', priceArea);
    if (ownerProductionRange) params.append('owner_production_range', ownerProductionRange);
    
    try {
        const response = await fetch(`/api/stations/filtered?${params.toString()}`);
        const data = await response.json();
        
        if (data.success) {
            filteredStations = data.data;
            displayStations(filteredStations);
            updateStatistics(filteredStations);
            updateLastUpdated(data.timestamp);
            hideLoading();
        } else {
            showError('Failed to apply filters: ' + data.error);
        }
    } catch (error) {
        showError('Error applying filters: ' + error.message);
    }
}

// Clear all filters
function clearFilters() {
    document.getElementById('minGwh').value = '';
    document.getElementById('maxGwh').value = '';
    document.getElementById('countyFilter').value = '';
    document.getElementById('ownerFilter').value = '';
    document.getElementById('regulationFilter').value = '';
    document.getElementById('priceAreaFilter').value = '';
    document.getElementById('ownerProductionFilter').value = '';
    
    // Reset to show all stations
    filteredStations = [...allStations];
    displayStations(filteredStations);
    updateStatistics(filteredStations);
}

// Refresh data from API
function refreshData() {
    loadStations();
}

// Display stations in table
function displayStations(stations) {
    const tbody = document.getElementById('plantTableBody');
    tbody.innerHTML = '';
    
    if (stations.length === 0) {
        document.getElementById('dataTable').style.display = 'none';
        document.getElementById('noDataMessage').style.display = 'block';
        return;
    }
    
    document.getElementById('dataTable').style.display = 'block';
    document.getElementById('noDataMessage').style.display = 'none';
    
    stations.forEach(station => {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td>
                <strong>${station.name}</strong>
                <br><small class="text-muted">ID: ${station.station_id}</small>
            </td>
            <td>
                <span class="badge bg-primary badge-custom">${station.owner}</span>
            </td>
            <td>
                <strong>${station.owner_total_production_gwh ? station.owner_total_production_gwh.toFixed(1) : '-'} GWh</strong>
                <br><small class="text-muted">total across all plants</small>
            </td>
            <td>
                ${station.county}<br>
                <small class="text-muted">${station.municipality}</small>
            </td>
            <td>${station.river_name || '-'}</td>
            <td>
                <strong>${station.estimated_capacity_mw ? station.estimated_capacity_mw.toFixed(1) : '-'} MW</strong>
            </td>
            <td>
                <div class="d-flex align-items-center">
                    <span class="me-2"><strong>${station.estimated_production_gwh ? station.estimated_production_gwh.toFixed(1) : '-'} GWh</strong></span>
                    ${station.estimated_production_gwh ? `<div class="capacity-bar" style="width: 60px;">
                        <div class="capacity-fill" style="width: ${Math.min(100, (station.estimated_production_gwh / 20) * 100)}%"></div>
                    </div>` : ''}
                </div>
            </td>
            <td>${station.drainage_area_km2 ? station.drainage_area_km2.toFixed(1) + ' km²' : '-'}</td>
            <td>${station.elevation_m ? station.elevation_m.toFixed(0) + ' m' : '-'}</td>
            <td>
                <span class="badge bg-success badge-custom">${station.price_area || '-'}</span>
            </td>
            <td>
                <span class="badge bg-info badge-custom">${station.regulation_type || '-'}</span>
            </td>
        `;
        tbody.appendChild(row);
    });
}

// Update statistics
function updateStatistics(stations) {
    const totalPlants = stations.length;
    const totalCapacity = stations.reduce((sum, s) => sum + (s.estimated_capacity_mw || 0), 0);
    const totalProduction = stations.reduce((sum, s) => sum + (s.estimated_production_gwh || 0), 0);
    
    document.getElementById('totalPlants').textContent = totalPlants.toLocaleString();
    document.getElementById('totalCapacity').textContent = totalCapacity.toFixed(1) + ' MW';
    document.getElementById('totalProduction').textContent = totalProduction.toFixed(1) + ' GWh';
    
    document.getElementById('statsRow').style.display = 'block';
}

// Update last updated timestamp
function updateLastUpdated(timestamp) {
    const date = new Date(timestamp);
    document.getElementById('lastUpdated').textContent = date.toLocaleString();
}

// Show loading indicator
function showLoading() {
    document.getElementById('loadingIndicator').style.display = 'block';
    document.getElementById('dataTable').style.display = 'none';
    document.getElementById('noDataMessage').style.display = 'none';
}

// Hide loading indicator
function hideLoading() {
    document.getElementById('loadingIndicator').style.display = 'none';
}

// Show error message
function showError(message) {
    hideLoading();
    document.getElementById('noDataMessage').innerHTML = `
        <i class="fas fa-exclamation-triangle fa-3x text-danger mb-3"></i>
        <h5>Error</h5>
        <p>${message}</p>
        <button class="btn btn-primary" onclick="refreshData()">Try Again</button>
    `;
    document.getElementById('noDataMessage').style.display = 'block';
}

// Load owner analytics
async function loadOwnerAnalytics() {
    showOwnerAnalyticsLoading();
    
    try {
        const response = await fetch('/api/owner-analytics');
        const data = await response.json();
        
        if (data.success) {
            displayOwnerAnalytics(data.production_ranges);
            hideOwnerAnalyticsLoading();
        } else {
            showOwnerAnalyticsError('Failed to load owner analytics: ' + data.error);
        }
    } catch (error) {
        showOwnerAnalyticsError('Error loading owner analytics: ' + error.message);
    }
}

// Display owner analytics
function displayOwnerAnalytics(productionRanges) {
    // Display production ranges
    const rangesContainer = document.getElementById('productionRanges');
    rangesContainer.innerHTML = '';
    
    const rangeColors = {
        '0-1 GWh': '#28a745',
        '1-5 GWh': '#20c997', 
        '5-10 GWh': '#ffc107',
        '10-25 GWh': '#fd7e14',
        '25-50 GWh': '#e83e8c',
        '50-100 GWh': '#6f42c1',
        '100+ GWh': '#dc3545'
    };
    
    Object.entries(productionRanges).forEach(([range, count]) => {
        const col = document.createElement('div');
        col.className = 'col-md-3 mb-3';
        col.innerHTML = `
            <div class="card text-center" style="border-left: 4px solid ${rangeColors[range]}">
                <div class="card-body py-2">
                    <h6 class="card-title mb-1">${range}</h6>
                    <h4 class="text-primary mb-0">${count}</h4>
                    <small class="text-muted">owners</small>
                </div>
            </div>
        `;
        rangesContainer.appendChild(col);
    });
    
    document.getElementById('ownerAnalytics').style.display = 'block';
}

// Show owner analytics loading
function showOwnerAnalyticsLoading() {
    document.getElementById('ownerAnalyticsLoading').style.display = 'block';
    document.getElementById('ownerAnalytics').style.display = 'none';
}

// Hide owner analytics loading
function hideOwnerAnalyticsLoading() {
    document.getElementById('ownerAnalyticsLoading').style.display = 'none';
}

// Show owner analytics error
function showOwnerAnalyticsError(message) {
    hideOwnerAnalyticsLoading();
    document.getElementById('ownerAnalytics').innerHTML = `
        <div class="text-center py-5">
            <i class="fas fa-exclamation-triangle fa-3x text-danger mb-3"></i>
            <h5>Error</h5>
            <p>${message}</p>
            <button class="btn btn-primary" onclick="loadOwnerAnalytics()">Try Again</button>
        </div>
    `;
    document.getElementById('ownerAnalytics').style.display = 'block';
}

// Refresh owner analytics
function refreshOwnerAnalytics() {
    loadOwnerAnalytics();
}

// Auto-refresh every 5 minutes
setInterval(refreshData, 5 * 60 * 1000);


