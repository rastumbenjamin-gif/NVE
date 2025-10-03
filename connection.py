"""
NVE API Connection Module
Connects to Norwegian Water Resources and Energy Directorate (NVE) APIs
for accessing small hydro plant data.
"""

import requests
import json
from typing import Dict, List, Optional, Any
from datetime import datetime, date
import pandas as pd


class NVEConnection:
    """Connection class for NVE APIs"""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize NVE connection
        
        Args:
            api_key: API key for authentication (get from https://hydapi.nve.no/Users)
        """
        self.api_key = api_key
        self.session = requests.Session()
        
        # Base URLs for different NVE APIs
        self.hydapi_base = "https://hydapi.nve.no/api/v1"
        self.veps_base = "https://vepsapi.nve.no"
        # Try alternative endpoints for hydro power data
        self.vannkraft_base = "https://www.nve.no/api"
        self.public_base = "https://www.nve.no"
        
        # Set headers
        self.session.headers.update({
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        })
        
        if self.api_key:
            self.session.headers.update({'X-API-Key': self.api_key})
    
    def get_hydapi_stations(self, limit: int = 100) -> Dict:
        """
        Get stations from HydAPI
        
        Args:
            limit: Maximum number of stations to retrieve
        
        Returns:
            Dictionary containing station information
        """
        endpoint = f"{self.hydapi_base}/Stations"
        params = {
            'limit': limit
        }
        
        try:
            response = self.session.get(endpoint, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error fetching stations: {e}")
            return {}
    
    def get_hydapi_timeseries(self, station_id: str, parameter: int = 1001, 
                            from_date: str = None, to_date: str = None) -> Dict:
        """
        Get time series data from HydAPI
        
        Args:
            station_id: Station identifier
            parameter: Parameter code (1000=water level, 1001=discharge, 1003=water temperature)
            from_date: Start date (YYYY-MM-DD)
            to_date: End date (YYYY-MM-DD)
        
        Returns:
            Dictionary containing time series data
        """
        endpoint = f"{self.hydapi_base}/Timeseries"
        params = {
            'StationId': station_id,
            'Parameter': parameter,
            'ResolutionTime': 1440  # Daily resolution
        }
        
        if from_date:
            params['From'] = from_date
        if to_date:
            params['To'] = to_date
        
        try:
            response = self.session.get(endpoint, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error fetching timeseries: {e}")
            return {}
    
    def get_station_metadata(self, station_id: str) -> Dict:
        """
        Get metadata for a specific station
        
        Args:
            station_id: Station identifier
        
        Returns:
            Dictionary containing station metadata
        """
        endpoint = f"{self.hydapi_base}/Stations/{station_id}"
        
        try:
            response = self.session.get(endpoint)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error fetching station metadata: {e}")
            return {}
    
    def get_hydro_power_plants(self, min_capacity: float = 0, max_capacity: float = 10) -> Dict:
        """
        Get small hydro power plants data from various NVE sources
        
        Args:
            min_capacity: Minimum capacity in MW
            max_capacity: Maximum capacity in MW (10 MW is typical threshold for small hydro)
        
        Returns:
            Dictionary containing hydro power plant information
        """
        # Try different endpoints
        endpoints = [
            f"{self.vannkraft_base}/vannkraft",
            f"{self.public_base}/umbraco/api/VannkraftDatabase",
            f"{self.public_base}/api/vannkraft"
        ]
        
        for endpoint in endpoints:
            try:
                response = self.session.get(endpoint)
                if response.status_code == 200:
                    try:
                        return response.json()
                    except json.JSONDecodeError:
                        # If not JSON, might be HTML or other format
                        continue
            except requests.exceptions.RequestException:
                continue
        
        print("No accessible hydro power plants endpoint found")
        return {}
    
    def get_sample_small_hydro_data(self) -> Dict:
        """
        Get sample data for small hydro plants (mock data for demonstration)
        
        Returns:
            Dictionary containing sample small hydro plant data
        """
        return {
            "plants": [
                {
                    "id": "SH001",
                    "name": "Sample Small Hydro Plant 1",
                    "location": {
                        "county": "Hordaland",
                        "municipality": "Voss",
                        "latitude": 60.6284,
                        "longitude": 6.4173
                    },
                    "capacity_mw": 2.5,
                    "installed_capacity_kw": 2500,
                    "annual_production_gwh": 8.5,
                    "status": "Active",
                    "commissioning_year": 2020,
                    "turbine_type": "Pelton",
                    "head_m": 45,
                    "flow_m3s": 7.2
                },
                {
                    "id": "SH002", 
                    "name": "Sample Small Hydro Plant 2",
                    "location": {
                        "county": "Sogn og Fjordane",
                        "municipality": "Luster",
                        "latitude": 61.4500,
                        "longitude": 7.3333
                    },
                    "capacity_mw": 1.8,
                    "installed_capacity_kw": 1800,
                    "annual_production_gwh": 6.2,
                    "status": "Active",
                    "commissioning_year": 2018,
                    "turbine_type": "Francis",
                    "head_m": 32,
                    "flow_m3s": 6.8
                },
                {
                    "id": "SH003",
                    "name": "Sample Small Hydro Plant 3", 
                    "location": {
                        "county": "Oppland",
                        "municipality": "Lom",
                        "latitude": 61.8370,
                        "longitude": 8.5646
                    },
                    "capacity_mw": 3.2,
                    "installed_capacity_kw": 3200,
                    "annual_production_gwh": 10.8,
                    "status": "Active",
                    "commissioning_year": 2019,
                    "turbine_type": "Kaplan",
                    "head_m": 28,
                    "flow_m3s": 12.5
                }
            ],
            "summary": {
                "total_plants": 3,
                "total_capacity_mw": 7.5,
                "total_annual_production_gwh": 25.5,
                "average_capacity_mw": 2.5,
                "counties": ["Hordaland", "Sogn og Fjordane", "Oppland"]
            }
        }
    
    def get_veps_data(self, station_id: str, parameter: str, 
                     from_date: str = None, to_date: str = None) -> Dict:
        """
        Get data from VEPS API
        
        Args:
            station_id: Station identifier
            parameter: Parameter to retrieve
            from_date: Start date (YYYY-MM-DD)
            to_date: End date (YYYY-MM-DD)
        
        Returns:
            Dictionary containing VEPS data
        """
        endpoint = f"{self.veps_base}/api/timeseries"
        params = {
            'stationId': station_id,
            'parameter': parameter
        }
        
        if from_date:
            params['from'] = from_date
        if to_date:
            params['to'] = to_date
        
        try:
            response = self.session.get(endpoint, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error fetching VEPS data: {e}")
            return {}
    
    def search_small_hydro_stations(self, limit: int = 50) -> List[Dict]:
        """
        Search for stations that might be related to small hydro plants
        
        Args:
            limit: Maximum number of stations to return
        
        Returns:
            List of station dictionaries
        """
        # Get stations from HydAPI
        stations_data = self.get_hydapi_stations(limit=limit)
        
        stations = []
        if 'data' in stations_data:
            for station in stations_data['data'][:limit]:
                # Look for stations with discharge data (most relevant for hydro)
                has_discharge = any(
                    series.get('parameter') == 1001 for series in station.get('seriesList', [])
                )
                
                if has_discharge:
                    station_info = {
                        'station_id': station.get('stationId'),
                        'name': station.get('stationName'),
                        'latitude': station.get('latitude'),
                        'longitude': station.get('longitude'),
                        'elevation': station.get('masl'),
                        'county': station.get('countyName'),
                        'municipality': station.get('councilName'),
                        'active': station.get('stationStatusName') == 'Aktiv',
                        'station_type': station.get('stationTypeName', ''),
                        'owner': station.get('owner', ''),
                        'drainage_basin_area': station.get('drainageBasinArea'),
                        'river_name': station.get('riverName'),
                        'regulation_type': station.get('catchmentRegTypeName', ''),
                        'series_list': station.get('seriesList', [])
                    }
                    stations.append(station_info)
        
        return stations
    
    def get_station_recent_data(self, station_id: str, days: int = 7) -> Dict:
        """
        Get recent data for a specific station
        
        Args:
            station_id: Station identifier
            days: Number of recent days to retrieve
        
        Returns:
            Dictionary containing recent data
        """
        from_date = (datetime.now() - pd.Timedelta(days=days)).strftime('%Y-%m-%d')
        to_date = datetime.now().strftime('%Y-%m-%d')
        
        return self.get_hydapi_timeseries(station_id, 1001, from_date, to_date)
    
    def analyze_small_hydro_potential(self, stations: List[Dict]) -> pd.DataFrame:
        """
        Analyze stations for small hydro potential
        
        Args:
            stations: List of station dictionaries
        
        Returns:
            DataFrame with analysis results
        """
        analysis_data = []
        
        for station in stations:
            station_id = station.get('station_id')
            if not station_id:
                continue
            
            # Get recent discharge data
            recent_data = self.get_station_recent_data(station_id, days=7)
            
            if 'data' in recent_data and recent_data['data']:
                values = [point.get('value') for point in recent_data['data'] if point.get('value') is not None]
                
                if values:
                    analysis = {
                        'station_id': station_id,
                        'name': station.get('name'),
                        'location': f"{station.get('latitude')}, {station.get('longitude')}",
                        'county': station.get('county'),
                        'elevation': station.get('elevation'),
                        'drainage_area_km2': station.get('drainage_basin_area'),
                        'river_name': station.get('river_name'),
                        'owner': station.get('owner'),
                        'regulation_type': station.get('regulation_type'),
                        'avg_discharge_m3s': sum(values) / len(values),
                        'max_discharge_m3s': max(values),
                        'min_discharge_m3s': min(values),
                        'data_points': len(values),
                        'potential_score': min(values) / max(values) if max(values) > 0 else 0
                    }
                    analysis_data.append(analysis)
        
        return pd.DataFrame(analysis_data)


def estimate_hydro_capacity(drainage_area, annual_runoff, elevation_drop=50):
    """
    Estimate hydroelectric capacity based on drainage area and runoff
    
    Args:
        drainage_area: Drainage basin area in km²
        annual_runoff: Annual runoff in mm
        elevation_drop: Estimated head in meters (default 50m)
    
    Returns:
        Estimated capacity in MW and annual production in GWh
    """
    if not drainage_area or not annual_runoff:
        return None, None
    
    # Convert units
    area_m2 = drainage_area * 1e6  # km² to m²
    runoff_m = annual_runoff / 1000  # mm to m
    
    # Calculate annual flow volume
    annual_flow_m3 = area_m2 * runoff_m
    
    # Convert to average flow rate
    avg_flow_m3s = annual_flow_m3 / (365.25 * 24 * 3600)
    
    # Estimate power (P = ρ * g * Q * H * efficiency)
    rho = 1000  # Water density kg/m³
    g = 9.81    # Gravity m/s²
    efficiency = 0.8  # Typical hydro efficiency
    
    power_watts = rho * g * avg_flow_m3s * elevation_drop * efficiency
    power_mw = power_watts / 1e6
    
    # Estimate annual production (capacity factor ~0.4-0.6 for hydro)
    capacity_factor = 0.5
    annual_production_gwh = power_mw * 8760 * capacity_factor / 1000
    
    return power_mw, annual_production_gwh


def main():
    """
    Main function to find hydro plants in 4-10 GWh range
    """
    print("NVE Hydro Plant Analysis - 4-10 GWh Range")
    print("=" * 60)
    
    # Initialize connection with API key
    api_key = "ol72Cs2TVUyZmrL6WRbW3Q=="
    nve = NVEConnection(api_key=api_key)
    
    print("1. Fetching all stations with energy company owners...")
    all_stations = nve.get_hydapi_stations(limit=1000)
    
    if 'data' in all_stations:
        print(f"Total stations available: {len(all_stations['data'])}")
        
        # Filter for energy company owned stations
        energy_stations = []
        for station in all_stations['data']:
            owner = station.get('owner', '')
            if any(keyword in owner.upper() for keyword in ['ENERGI', 'KRAFT', 'AS', 'SA']):
                energy_stations.append(station)
        
        print(f"Energy company owned stations: {len(energy_stations)}")
        
        # Analyze each station for estimated capacity
        target_plants = []
        for station in energy_stations:
            station_id = station.get('stationId')
            name = station.get('stationName', 'Unknown')
            owner = station.get('owner', 'Unknown')
            county = station.get('countyName', 'Unknown')
            municipality = station.get('councilName', 'Unknown')
            drainage_area = station.get('drainageBasinArea')
            annual_runoff = station.get('annualRunoff')
            elevation = station.get('masl', 0)
            
            # Estimate capacity
            estimated_mw, estimated_gwh = estimate_hydro_capacity(
                drainage_area, annual_runoff, elevation_drop=50
            )
            
            if estimated_gwh and 4 <= estimated_gwh <= 10:
                target_plants.append({
                    'station_id': station_id,
                    'name': name,
                    'owner': owner,
                    'county': county,
                    'municipality': municipality,
                    'drainage_area_km2': drainage_area,
                    'annual_runoff_mm': annual_runoff,
                    'elevation_m': elevation,
                    'estimated_capacity_mw': estimated_mw,
                    'estimated_production_gwh': estimated_gwh,
                    'station_type': station.get('stationTypeName', ''),
                    'regulation_type': station.get('catchmentRegTypeName', ''),
                    'river_name': station.get('riverName', '')
                })
        
        # Sort by estimated production
        target_plants.sort(key=lambda x: x['estimated_production_gwh'], reverse=True)
        
        print(f"\n2. Found {len(target_plants)} hydro plants in 4-10 GWh range:")
        print("=" * 80)
        
        for i, plant in enumerate(target_plants, 1):
            print(f"{i:2d}. {plant['name']} ({plant['station_id']})")
            print(f"    Owner: {plant['owner']}")
            print(f"    Location: {plant['county']}, {plant['municipality']}")
            print(f"    River: {plant['river_name']}")
            print(f"    Drainage Area: {plant['drainage_area_km2']:.1f} km²")
            print(f"    Annual Runoff: {plant['annual_runoff_mm']:.1f} mm")
            print(f"    Elevation: {plant['elevation_m']:.0f} m")
            print(f"    Estimated Capacity: {plant['estimated_capacity_mw']:.1f} MW")
            print(f"    Estimated Production: {plant['estimated_production_gwh']:.1f} GWh/year")
            print(f"    Station Type: {plant['station_type']}")
            print(f"    Regulation: {plant['regulation_type']}")
            print()
        
        # Group by owner
        print("\n3. Plants grouped by owner:")
        print("=" * 50)
        owner_groups = {}
        for plant in target_plants:
            owner = plant['owner']
            if owner not in owner_groups:
                owner_groups[owner] = []
            owner_groups[owner].append(plant)
        
        for owner, plants in sorted(owner_groups.items(), key=lambda x: len(x[1]), reverse=True):
            total_capacity = sum(p['estimated_capacity_mw'] for p in plants)
            total_production = sum(p['estimated_production_gwh'] for p in plants)
            print(f"\n{owner}:")
            print(f"  Plants: {len(plants)}")
            print(f"  Total Capacity: {total_capacity:.1f} MW")
            print(f"  Total Production: {total_production:.1f} GWh/year")
            for plant in plants:
                print(f"    - {plant['name']}: {plant['estimated_production_gwh']:.1f} GWh")
        
        # Summary statistics
        print(f"\n4. Summary Statistics:")
        print("=" * 30)
        print(f"Total plants in range: {len(target_plants)}")
        print(f"Total estimated capacity: {sum(p['estimated_capacity_mw'] for p in target_plants):.1f} MW")
        print(f"Total estimated production: {sum(p['estimated_production_gwh'] for p in target_plants):.1f} GWh/year")
        print(f"Average plant capacity: {sum(p['estimated_capacity_mw'] for p in target_plants)/len(target_plants):.1f} MW")
        print(f"Average plant production: {sum(p['estimated_production_gwh'] for p in target_plants)/len(target_plants):.1f} GWh/year")
        
        # Export to CSV
        import csv
        filename = 'hydro_plants_4_10_gwh.csv'
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = ['station_id', 'name', 'owner', 'county', 'municipality', 
                         'river_name', 'drainage_area_km2', 'annual_runoff_mm', 
                         'elevation_m', 'estimated_capacity_mw', 'estimated_production_gwh',
                         'station_type', 'regulation_type']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            for plant in target_plants:
                writer.writerow(plant)
        
        print(f"\nData exported to: {filename}")
    
    else:
        print("Failed to fetch station data")


if __name__ == "__main__":
    main()
