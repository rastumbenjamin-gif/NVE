"""
NVE Hydro Plant Web App
A web application for viewing and filtering Norwegian hydroelectric plant data
"""

from flask import Flask, render_template, request, jsonify
import requests
import json
from datetime import datetime
import pandas as pd
import os
from config import config

app = Flask(__name__)

# Load configuration
config_name = os.getenv('FLASK_CONFIG', 'default')
app.config.from_object(config[config_name])

# Norway Price Area Mapping (NO1-NO5)
NORWAY_PRICE_AREAS = {
    'NO1': ['Østfold', 'Akershus', 'Oslo', 'Buskerud', 'Vestfold', 'Telemark'],
    'NO2': ['Agder', 'Rogaland'],
    'NO3': ['Vestland', 'Møre og Romsdal', 'Trøndelag'],
    'NO4': ['Nordland', 'Troms og Finnmark'],
    'NO5': ['Finnmark', 'Troms']  # Note: Some areas might overlap
}

def get_price_area(county_name):
    """Map Norwegian county to Nord Pool price area"""
    if not county_name:
        return 'Unknown'
    
    for price_area, counties in NORWAY_PRICE_AREAS.items():
        if county_name in counties:
            return price_area
    
    return 'Unknown'

class NVEWebAPI:
    """NVE API wrapper for web app"""
    
    def __init__(self, api_key):
        self.api_key = api_key
        self.base_url = "https://hydapi.nve.no/api/v1"
        self.session = requests.Session()
        self.session.headers.update({
            'Content-Type': 'application/json',
            'Accept': 'application/json',
            'X-API-Key': api_key
        })
    
    def get_all_stations(self, limit=2000):
        """Get all stations from NVE API"""
        endpoint = f"{self.base_url}/Stations"
        params = {'limit': limit}
        
        try:
            response = self.session.get(endpoint, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error fetching stations: {e}")
            return {'data': []}
    
    def filter_energy_stations(self, stations_data):
        """Filter stations owned by energy companies"""
        if 'data' not in stations_data:
            return []
        
        energy_stations = []
        for station in stations_data['data']:
            owner = station.get('owner', '')
            if any(keyword in owner.upper() for keyword in ['ENERGI', 'KRAFT', 'AS', 'SA']):
                energy_stations.append(station)
        
        return energy_stations
    
    def estimate_hydro_capacity(self, drainage_area, annual_runoff, elevation_drop=50):
        """Estimate hydroelectric capacity"""
        if not drainage_area or not annual_runoff:
            return None, None
        
        # Convert units
        area_m2 = drainage_area * 1e6
        runoff_m = annual_runoff / 1000
        
        # Calculate annual flow volume
        annual_flow_m3 = area_m2 * runoff_m
        
        # Convert to average flow rate
        avg_flow_m3s = annual_flow_m3 / (365.25 * 24 * 3600)
        
        # Estimate power
        rho = 1000  # Water density kg/m³
        g = 9.81    # Gravity m/s²
        efficiency = 0.8  # Typical hydro efficiency
        
        power_watts = rho * g * avg_flow_m3s * elevation_drop * efficiency
        power_mw = power_watts / 1e6
        
        # Estimate annual production
        capacity_factor = 0.5
        annual_production_gwh = power_mw * 8760 * capacity_factor / 1000
        
        return power_mw, annual_production_gwh
    
    def process_stations(self, stations_data):
        """Process stations data for web display"""
        energy_stations = self.filter_energy_stations(stations_data)
        processed_stations = []
        
        for station in energy_stations:
            drainage_area = station.get('drainageBasinArea')
            annual_runoff = station.get('annualRunoff')
            elevation = station.get('masl', 0)
            
            # Estimate capacity
            estimated_mw, estimated_gwh = self.estimate_hydro_capacity(
                drainage_area, annual_runoff, elevation_drop=50
            )
            
            county_name = station.get('countyName', 'Unknown')
            processed_station = {
                'station_id': station.get('stationId'),
                'name': station.get('stationName', 'Unknown'),
                'owner': station.get('owner', 'Unknown'),
                'county': county_name,
                'municipality': station.get('councilName', 'Unknown'),
                'river_name': station.get('riverName', ''),
                'drainage_area_km2': drainage_area,
                'annual_runoff_mm': annual_runoff,
                'elevation_m': elevation,
                'estimated_capacity_mw': estimated_mw,
                'estimated_production_gwh': estimated_gwh,
                'station_type': station.get('stationTypeName', ''),
                'regulation_type': station.get('catchmentRegTypeName', ''),
                'latitude': station.get('latitude'),
                'longitude': station.get('longitude'),
                'price_area': get_price_area(county_name)
            }
            processed_stations.append(processed_station)
        
        # Calculate owner totals and add to each station
        owner_stats = self.calculate_owner_production_stats(processed_stations)
        for station in processed_stations:
            owner = station['owner']
            if owner in owner_stats:
                station['owner_total_production_gwh'] = owner_stats[owner]['total_production_gwh']
            else:
                station['owner_total_production_gwh'] = 0
        
        return processed_stations
    
    def calculate_owner_production_stats(self, stations):
        """Calculate total production statistics by owner"""
        owner_stats = {}
        
        for station in stations:
            owner = station.get('owner', 'Unknown')
            capacity = station.get('estimated_capacity_mw', 0) or 0
            production = station.get('estimated_production_gwh', 0) or 0
            
            if owner not in owner_stats:
                owner_stats[owner] = {
                    'total_capacity_mw': 0,
                    'total_production_gwh': 0,
                    'plant_count': 0,
                    'plants': []
                }
            
            owner_stats[owner]['total_capacity_mw'] += capacity
            owner_stats[owner]['total_production_gwh'] += production
            owner_stats[owner]['plant_count'] += 1
            owner_stats[owner]['plants'].append({
                'name': station.get('name'),
                'capacity_mw': capacity,
                'production_gwh': production
            })
        
        return owner_stats

# Initialize NVE API
NVE_API_KEY = app.config['NVE_API_KEY']
nve_api = NVEWebAPI(NVE_API_KEY)

@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')

@app.route('/api/stations')
def get_stations():
    """API endpoint to get all stations"""
    try:
        # Get fresh data from NVE API
        stations_data = nve_api.get_all_stations()
        processed_stations = nve_api.process_stations(stations_data)
        
        return jsonify({
            'success': True,
            'data': processed_stations,
            'timestamp': datetime.now().isoformat(),
            'count': len(processed_stations)
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'data': [],
            'count': 0
        })

@app.route('/api/stations/filtered')
def get_filtered_stations():
    """API endpoint to get filtered stations"""
    try:
        # Get query parameters
        min_gwh = request.args.get('min_gwh', type=float)
        max_gwh = request.args.get('max_gwh', type=float)
        county = request.args.get('county', '')
        owner = request.args.get('owner', '')
        regulation_type = request.args.get('regulation_type', '')
        price_area = request.args.get('price_area', '')
        owner_production_range = request.args.get('owner_production_range', '')
        
        # Get fresh data from NVE API
        stations_data = nve_api.get_all_stations()
        processed_stations = nve_api.process_stations(stations_data)
        
        # Apply filters
        filtered_stations = processed_stations
        
        if min_gwh is not None:
            filtered_stations = [s for s in filtered_stations 
                               if s['estimated_production_gwh'] and s['estimated_production_gwh'] >= min_gwh]
        
        if max_gwh is not None:
            filtered_stations = [s for s in filtered_stations 
                               if s['estimated_production_gwh'] and s['estimated_production_gwh'] <= max_gwh]
        
        if county:
            filtered_stations = [s for s in filtered_stations 
                               if county.lower() in s['county'].lower()]
        
        if owner:
            filtered_stations = [s for s in filtered_stations 
                               if owner.lower() in s['owner'].lower()]
        
        if regulation_type:
            filtered_stations = [s for s in filtered_stations 
                               if regulation_type.lower() in s['regulation_type'].lower()]
        
        if price_area:
            filtered_stations = [s for s in filtered_stations 
                               if price_area.upper() == s['price_area'].upper()]
        
        # Filter by owner production range
        if owner_production_range:
            # Get owner analytics to filter by total production
            owner_stats = nve_api.calculate_owner_production_stats(processed_stations)
            
            # Parse production range
            if owner_production_range == '0-1':
                min_prod, max_prod = 0, 1
            elif owner_production_range == '1-5':
                min_prod, max_prod = 1, 5
            elif owner_production_range == '5-10':
                min_prod, max_prod = 5, 10
            elif owner_production_range == '10-25':
                min_prod, max_prod = 10, 25
            elif owner_production_range == '25-50':
                min_prod, max_prod = 25, 50
            elif owner_production_range == '50-100':
                min_prod, max_prod = 50, 100
            elif owner_production_range == '100+':
                min_prod, max_prod = 100, float('inf')
            else:
                min_prod, max_prod = 0, float('inf')
            
            # Filter owners by production range
            qualifying_owners = [
                owner for owner, stats in owner_stats.items()
                if min_prod <= stats['total_production_gwh'] < max_prod
            ]
            
            # Filter stations by qualifying owners
            filtered_stations = [s for s in filtered_stations 
                               if s['owner'] in qualifying_owners]
        
        return jsonify({
            'success': True,
            'data': filtered_stations,
            'timestamp': datetime.now().isoformat(),
            'count': len(filtered_stations),
            'filters': {
                'min_gwh': min_gwh,
                'max_gwh': max_gwh,
                'county': county,
                'owner': owner,
                'regulation_type': regulation_type,
                'price_area': price_area,
                'owner_production_range': owner_production_range
            }
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'data': [],
            'count': 0
        })

@app.route('/api/owner-analytics')
def get_owner_analytics():
    """Get owner production analytics"""
    try:
        stations_data = nve_api.get_all_stations()
        processed_stations = nve_api.process_stations(stations_data)
        owner_stats = nve_api.calculate_owner_production_stats(processed_stations)
        
        # Calculate production ranges for filtering (more granular)
        production_ranges = {
            '0-1 GWh': 0,
            '1-5 GWh': 0,
            '5-10 GWh': 0,
            '10-25 GWh': 0,
            '25-50 GWh': 0,
            '50-100 GWh': 0,
            '100+ GWh': 0
        }
        
        for owner, stats in owner_stats.items():
            total_production = stats['total_production_gwh']
            if total_production < 1:
                production_ranges['0-1 GWh'] += 1
            elif total_production < 5:
                production_ranges['1-5 GWh'] += 1
            elif total_production < 10:
                production_ranges['5-10 GWh'] += 1
            elif total_production < 25:
                production_ranges['10-25 GWh'] += 1
            elif total_production < 50:
                production_ranges['25-50 GWh'] += 1
            elif total_production < 100:
                production_ranges['50-100 GWh'] += 1
            else:
                production_ranges['100+ GWh'] += 1
        
        return jsonify({
            'success': True,
            'production_ranges': production_ranges,
            'total_owners': len(owner_stats)
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'production_ranges': {},
            'total_owners': 0
        })

@app.route('/api/filter-options')
def get_filter_options():
    """Get available filter options"""
    try:
        stations_data = nve_api.get_all_stations()
        processed_stations = nve_api.process_stations(stations_data)
        
        # Extract unique values for filters
        counties = sorted(list(set(s['county'] for s in processed_stations if s['county'])))
        owners = sorted(list(set(s['owner'] for s in processed_stations if s['owner'])))
        regulation_types = sorted(list(set(s['regulation_type'] for s in processed_stations if s['regulation_type'])))
        price_areas = sorted(list(set(s['price_area'] for s in processed_stations if s['price_area'])))
        
        return jsonify({
            'success': True,
            'counties': counties,
            'owners': owners,
            'regulation_types': regulation_types,
            'price_areas': price_areas
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'counties': [],
            'owners': [],
            'regulation_types': [],
            'price_areas': []
        })

if __name__ == '__main__':
    port = app.config.get('PORT', 5001)
    debug = app.config.get('DEBUG', False)
    app.run(debug=debug, host='0.0.0.0', port=port)

