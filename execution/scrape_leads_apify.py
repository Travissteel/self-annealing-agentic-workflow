"""
Apify Lead Scraper
==================
Scrapes leads from various sources using Apify actors.

Usage:
    python scrape_leads_apify.py --source google_maps --query "dentists" --location "Texas" --count 100 --output leads.json

Sources:
    - google_maps: Local businesses via Google Maps
    - linkedin: Profiles via LinkedIn scraper
    - yellow_pages: Business listings
"""

import argparse
import json
import os
import time
import logging
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('.tmp/logs/scrape_leads.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Apify actor IDs
ACTORS = {
    'google_maps': 'compass/crawler-google-places',
    'linkedin_profiles': 'curious_coder/linkedin-profile-scraper',
    'linkedin_search': 'anchor/linkedin-search',
    'yellow_pages': 'drobnikj/crawler-yellow-pages',
}

def get_apify_client():
    """Initialize Apify client."""
    try:
        from apify_client import ApifyClient
        token = os.getenv('APIFY_API_TOKEN')
        if not token:
            raise ValueError("APIFY_API_TOKEN not found in environment")
        return ApifyClient(token)
    except ImportError:
        logger.error("apify-client not installed. Run: pip install apify-client")
        raise

def scrape_google_maps(client, query: str, location: str, count: int) -> list:
    """Scrape Google Maps for business listings."""
    logger.info(f"Starting Google Maps scrape: {query} in {location}")
    
    run_input = {
        "searchStringsArray": [f"{query} in {location}"],
        "maxCrawledPlacesPerSearch": count,
        "language": "en",
        "exportPlaceUrls": False,
        "includeHistogram": False,
        "includeOpeningHours": True,
        "includePeopleAlsoSearch": False,
        "includeReviews": False,
        "scrapeDirectories": False,
        "deeperCityScrape": False,
    }
    
    run = client.actor(ACTORS['google_maps']).call(run_input=run_input)
    
    results = []
    for item in client.dataset(run["defaultDatasetId"]).iterate_items():
        results.append(normalize_google_maps_result(item))
    
    logger.info(f"Scraped {len(results)} results from Google Maps")
    return results

def normalize_google_maps_result(item: dict) -> dict:
    """Normalize Google Maps result to standard schema."""
    return {
        'full_name': item.get('title', ''),
        'first_name': '',
        'last_name': '',
        'email': '',
        'phone': item.get('phone', ''),
        'website': item.get('website', ''),
        'company_name': item.get('title', ''),
        'address_street': item.get('street', ''),
        'address_city': item.get('city', ''),
        'address_state': item.get('state', ''),
        'address_zip': item.get('postalCode', ''),
        'latitude': item.get('location', {}).get('lat'),
        'longitude': item.get('location', {}).get('lng'),
        'categories': item.get('categories', []),
        'rating': item.get('totalScore'),
        'reviews_count': item.get('reviewsCount'),
        'source': 'google_maps',
        'source_url': item.get('url', ''),
        'scraped_date': datetime.now().isoformat(),
    }

def scrape_linkedin(client, query: str, location: str, count: int) -> list:
    """Scrape LinkedIn for profiles."""
    logger.info(f"Starting LinkedIn scrape: {query} in {location}")
    
    # Note: LinkedIn scraping requires careful rate limiting
    run_input = {
        "searchUrl": f"https://www.linkedin.com/search/results/people/?keywords={query}&geoUrn=%5B%22{location}%22%5D",
        "maxProfiles": count,
        "minDelay": 2,
        "maxDelay": 5,
    }
    
    run = client.actor(ACTORS['linkedin_search']).call(run_input=run_input)
    
    results = []
    for item in client.dataset(run["defaultDatasetId"]).iterate_items():
        results.append(normalize_linkedin_result(item))
    
    logger.info(f"Scraped {len(results)} results from LinkedIn")
    return results

def normalize_linkedin_result(item: dict) -> dict:
    """Normalize LinkedIn result to standard schema."""
    full_name = item.get('name', '')
    name_parts = full_name.split(' ', 1)
    
    return {
        'full_name': full_name,
        'first_name': name_parts[0] if name_parts else '',
        'last_name': name_parts[1] if len(name_parts) > 1 else '',
        'email': '',
        'phone': '',
        'linkedin_url': item.get('profileUrl', ''),
        'title': item.get('title', ''),
        'company_name': item.get('company', ''),
        'location': item.get('location', ''),
        'source': 'linkedin',
        'scraped_date': datetime.now().isoformat(),
    }

def deduplicate_leads(leads: list) -> list:
    """Remove duplicate leads based on key identifiers."""
    seen = set()
    unique = []
    
    for lead in leads:
        # Create identifier from available data
        identifiers = []
        if lead.get('email'):
            identifiers.append(('email', lead['email'].lower()))
        if lead.get('phone'):
            identifiers.append(('phone', lead['phone']))
        if lead.get('linkedin_url'):
            identifiers.append(('linkedin', lead['linkedin_url']))
        if lead.get('company_name') and lead.get('address_city'):
            identifiers.append(('company_city', f"{lead['company_name']}_{lead['address_city']}".lower()))
        
        # Check if any identifier is already seen
        is_duplicate = False
        for id_type, id_value in identifiers:
            key = f"{id_type}:{id_value}"
            if key in seen:
                is_duplicate = True
                break
            seen.add(key)
        
        if not is_duplicate:
            unique.append(lead)
    
    logger.info(f"Deduplication: {len(leads)} -> {len(unique)} leads ({len(leads) - len(unique)} duplicates removed)")
    return unique

def main():
    parser = argparse.ArgumentParser(description='Scrape leads from various sources using Apify')
    parser.add_argument('--source', required=True, choices=['google_maps', 'linkedin', 'yellow_pages'],
                        help='Data source to scrape')
    parser.add_argument('--query', required=True, help='Search query (e.g., "dentists", "SaaS founders")')
    parser.add_argument('--location', required=True, help='Geographic location to search')
    parser.add_argument('--count', type=int, default=100, help='Target number of leads')
    parser.add_argument('--output', default='.tmp/leads_raw.json', help='Output file path')
    parser.add_argument('--test', action='store_true', help='Run test scrape (25 leads only)')
    
    args = parser.parse_args()
    
    # Ensure output directory exists
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    Path('.tmp/logs').mkdir(parents=True, exist_ok=True)
    
    # Adjust count for test mode
    count = 25 if args.test else args.count
    
    logger.info(f"Starting {'test ' if args.test else ''}scrape: {args.query} in {args.location} ({count} leads)")
    
    try:
        client = get_apify_client()
        
        if args.source == 'google_maps':
            leads = scrape_google_maps(client, args.query, args.location, count)
        elif args.source == 'linkedin':
            leads = scrape_linkedin(client, args.query, args.location, count)
        else:
            raise ValueError(f"Source {args.source} not yet implemented")
        
        # Deduplicate
        leads = deduplicate_leads(leads)
        
        # Save results
        with open(args.output, 'w') as f:
            json.dump(leads, f, indent=2)
        
        logger.info(f"Saved {len(leads)} leads to {args.output}")
        
        # Print summary
        print(f"\n{'='*50}")
        print(f"SCRAPE COMPLETE")
        print(f"{'='*50}")
        print(f"Source: {args.source}")
        print(f"Query: {args.query}")
        print(f"Location: {args.location}")
        print(f"Leads scraped: {len(leads)}")
        print(f"Output: {args.output}")
        print(f"{'='*50}\n")
        
    except Exception as e:
        logger.error(f"Scrape failed: {str(e)}", exc_info=True)
        raise

if __name__ == '__main__':
    main()
