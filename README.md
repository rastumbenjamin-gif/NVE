# NVE Hydro Plant Database

A web application for viewing and filtering Norwegian hydroelectric plant data from the NVE (Norwegian Water Resources and Energy Directorate) API.

## Features

- **Real-time Data**: Fetches live data from NVE HydAPI
- **Advanced Filtering**: Filter by production range, county, owner, regulation type, price area, and owner total capacity
- **Owner Analytics**: View distribution of owners by total annual production
- **Interactive Dashboard**: Clean, responsive interface with Bootstrap
- **Price Area Mapping**: Automatic mapping of Norwegian counties to Nord Pool price areas (NO1-NO5)

## Installation

### Prerequisites

- Python 3.8+
- NVE API key

### Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd NVE
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   ```bash
   export NVE_API_KEY="your-api-key-here"
   export FLASK_CONFIG="development"  # or "production"
   ```

4. **Run the application**
   ```bash
   python app.py
   ```

5. **Open your browser**
   Navigate to `http://localhost:5001`

## Configuration

The application supports different configuration environments:

### Development (Default)
- Uses hardcoded API key for development
- Debug mode enabled
- Runs on port 5001

### Production
- Requires `NVE_API_KEY` environment variable
- Debug mode disabled
- Configurable port via `PORT` environment variable

## API Endpoints

- `GET /` - Main dashboard
- `GET /api/stations` - Get all hydro plant stations
- `GET /api/stations/filtered` - Get filtered stations with query parameters
- `GET /api/filter-options` - Get available filter options
- `GET /api/owner-analytics` - Get owner production distribution

### Filter Parameters

- `min_gwh` - Minimum annual production (GWh)
- `max_gwh` - Maximum annual production (GWh)
- `county` - County name (partial match)
- `owner` - Owner name (partial match)
- `regulation_type` - Regulation type (partial match)
- `price_area` - Price area (NO1, NO2, NO3, NO4, NO5)
- `owner_production_range` - Owner total production range (0-1, 1-5, 5-10, 10-25, 25-50, 50-100, 100+)

## Data Sources

- **NVE HydAPI**: Norwegian hydrological data API
- **NVE VEPS**: Vannkraft database for hydroelectric stations
- **Price Area Mapping**: Custom mapping of Norwegian counties to Nord Pool price areas

## Technical Details

### Capacity Estimation

The application estimates hydroelectric capacity using:
- Drainage basin area (km²)
- Annual runoff (mm)
- Elevation head (estimated from station elevation)
- Standard hydroelectric efficiency calculations

### Owner Analytics

Calculates total annual production per owner across all their plants and provides distribution statistics by production ranges.

## File Structure

```
NVE/
├── app.py                 # Main Flask application
├── config.py             # Configuration settings
├── connection.py         # NVE API connection utilities
├── requirements.txt      # Python dependencies
├── templates/
│   └── index.html       # Main dashboard template
├── static/
│   └── js/
│       └── app.js       # Frontend JavaScript
└── README.md            # This file
```

## Development

### Running in Development Mode

```bash
export FLASK_CONFIG="development"
python app.py
```

### Running in Production Mode

```bash
export FLASK_CONFIG="production"
export NVE_API_KEY="your-production-api-key"
export PORT=8080
python app.py
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License.

## Acknowledgments

- NVE (Norwegian Water Resources and Energy Directorate) for providing the API
- Bootstrap for the UI framework
- Font Awesome for icons