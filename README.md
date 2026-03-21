# OLX Lead Scraping Tool

A powerful GUI application for scraping vehicle listings from OLX India API, with advanced filtering, sorting, and database management capabilities.

## Features

- **Web Scraping**: Automated scraping of OLX listings using Playwright
- **Database Storage**: SQLite-based persistent storage for efficient data management
- **GUI Interface**: User-friendly Tkinter interface for easy interaction
- **Advanced Filtering**: Filter listings by:
  - Title/keyword search
  - Price range (min/max)
  - Location
  - Car body type (Hatchback, Sedan, SUV, MUV, Coupe)
- **Dynamic Sorting**: Sort results by:
  - Created date
  - Price
  - Title
  - Location
- **Quick Links**: Double-click any listing to open it directly on OLX website
- **Search History**: View and manage all previous searches
- **Real-time Updates**: Automatic status updates during scraping
- **JSON Export**: Dump the full raw API data for a search to `jsondumps/`
- **CSV Export**: Save the current filtered/sorted table view to `csvdumps/`

## Project Structure

```
.
├── gui_olx.py              # Main GUI application
├── direct_url.py           # Web scraper using Playwright
├── url_generator.py        # OLX API URL builder
├── db_manager.py           # SQLite database management
├── constants.py            # Configuration constants
├── olx_listings.db         # SQLite database (auto-created)
├── jsondumps/              # Raw JSON exports (auto-created)
├── csvdumps/               # CSV table exports (auto-created)
└── README.md               # This file
```

## Installation

### Prerequisites
- Python 3.8+
- pip (Python package manager)

### Dependencies

Install required packages:

```bash
pip install playwright
python -m playwright install chromium
```

## Usage

### Running the GUI Application

```bash
python gui_olx.py
```

This launches the interactive GUI where you can:
1. Enter a search term (e.g., "Maruti 800", "Alto K10")
2. Click "Search & Scrape" to fetch listings
3. Use filters and sorting to refine results
4. Double-click any listing to open it on OLX
5. Click "Dump JSON" to export the full raw data to `jsondumps/`
6. Click "Export CSV" to save the current table view to `csvdumps/`

![Video](https://github.com/user-attachments/assets/0ed6581e-4f24-445d-acc2-d40b259082dd)

### Command-Line Scraping

For direct scraping without GUI:

```bash
python direct_url.py
```

Follow the prompts to enter a search term and automatically save results to the database.

## GUI Features

### Search Panel
- **Search Term**: Enter what you're looking for
- **Search & Scrape**: Initiates the scraping process
- **Dump JSON**: Exports the full raw API data for the selected search to `jsondumps/{term}_{timestamp}.json`
- **Export CSV**: Saves the current filtered/sorted table to `csvdumps/{term}_{timestamp}.csv`

### Filters & Sort Panel
- **Title**: Search by partial keyword match (optional)
- **Price Range**: Set minimum and maximum prices (optional)
- **Location**: Filter by location name - partial match (optional)
- **Body Type**: Select specific car type or leave blank for all (optional)
- **Sort Options**: Choose sort column (created_at, price_value, title, location) and order (ASC/DESC)
- **Apply Filters**: Execute the filtered query with current settings

### Results Table
- Displays all matching listings with columns:
  - ID, User Name, Description, Created Date
  - Title, Car Body Type, Ad ID, Price, Business Status
- **Double-click** any row to open the OLX listing in your browser

### Search History
- Left panel shows all previous searches
- Click to load and view results from past searches
- Filters automatically reset when switching searches

## Database Schema

### Searches Table
```sql
CREATE TABLE searches (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    search_term TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
```

### Listings Table
```sql
CREATE TABLE listings (
    id TEXT PRIMARY KEY,
    search_id INTEGER NOT NULL,
    title TEXT,
    user_name TEXT,
    description TEXT,
    created_at TEXT,
    car_body_type TEXT,
    ad_id TEXT,
    is_business INTEGER,
    price_display TEXT,
    price_value REAL,
    location TEXT,
    raw_data TEXT,
    FOREIGN KEY (search_id) REFERENCES searches(id)
)
```

## Configuration

Edit the following files to customize:

**constants.py:**
```python
BASE_URL_OLX              # Base OLX API URL (https://api.olx.in/)
DEFAULT_SIZE              # Listings per page (default 40, max 40)
DEFAULT_PLATFORM          # API platform (web-desktop)
DEFAULT_LANG              # Language (en-IN)
```

**url_generator.py - generate_start_url():**
```python
location='1000001'        # Default location ID (All India: 1000001)
```

To change the default location, modify the `location` parameter in `generate_start_url()` function call.

## API Structure

The scraper constructs URLs like:
```
https://api.olx.in/relevance/v4/search?query=maruti+800&location=4058803&size=40&...
```

And extracts structured data including:
- Listing ID and title
- Price (display and raw value)
- Seller information
- Vehicle specifications (body type, year, mileage)
- Location details
- Creation timestamp

## How It Works

1. **URL Generation** (`url_generator.py`):
   - Takes search term and location
   - Builds OLX API URL with proper parameters
   - Uses urllib for URL encoding

2. **Web Scraping** (`direct_url.py`):
   - Uses Playwright to render and fetch JSON responses
   - Pagination support for retrieving all results
   - Handles network errors gracefully

3. **Data Storage** (`db_manager.py`):
   - Parses API responses
   - Stores listings in SQLite with indexed searches
   - Provides query methods for filtering and sorting

4. **GUI** (`gui_olx.py`):
   - Tkinter-based interface
   - Multi-threaded scraping to prevent UI freezing
   - Real-time filter application
   - Browser integration for quick access to listings

## Performance

- **Efficient Queries**: Indexed database for fast lookups
- **Pagination**: Handles large result sets seamlessly
- **Threading**: Non-blocking UI during long operations
- **Memory Efficient**: Streams data from database rather than loading all into memory

## Troubleshooting

### Issue: "Chromium not found"
**Solution**: Install Playwright browser
```bash
python -m playwright install chromium
```

### Issue: No results appear
**Solution**: 
- Check internet connection
- Verify search term is valid
- Try a different location ID in `constants.py`

### Issue: GUI doesn't respond during scraping
**Solution**: This is normal - the app uses threading. Wait for the status to show "Done"

## Future Enhancements

- [ ] Email notifications for price drops
- [ ] Advanced analytics dashboard
- [ ] Multi-location support
- [ ] Scheduled scraping
- [ ] Web-based UI alternative

## License

This project is provided as-is for educational purposes.

## Contributing

Contributions are welcome! Please feel free to submit issues and enhancement requests.

## Contact

For questions or support, please open an issue on GitHub.

---

**Note**: This tool is for educational purposes only.
