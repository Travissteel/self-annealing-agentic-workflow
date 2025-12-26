"""
WordPress REST API Client
=========================
Manage WordPress content via REST API - posts, pages, and GeoDirectory listings.

Usage:
    python wp_rest_client.py --action create_post --title "Test Post" --content "<p>Hello</p>" --status draft
    python wp_rest_client.py --action create_listing --data listing.json
    python wp_rest_client.py --action bulk_import --data listings.json --type listing
    python wp_rest_client.py --action get_categories --post-type gd_place

Actions:
    - create_post: Create a new post
    - create_page: Create a new page
    - create_listing: Create a GeoDirectory listing
    - bulk_import: Import multiple items
    - get_categories: List categories
    - get_posts: List posts
"""

import argparse
import json
import os
import logging
import base64
import time
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv
import requests

# Load environment variables
load_dotenv()

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('.tmp/logs/wordpress.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class WordPressClient:
    """WordPress REST API client."""
    
    def __init__(self, site_url: str = None, username: str = None, app_password: str = None):
        self.site_url = (site_url or os.getenv('WP_SITE_URL', '')).rstrip('/')
        self.username = username or os.getenv('WP_USERNAME', '')
        self.app_password = app_password or os.getenv('WP_APP_PASSWORD', '')
        
        if not all([self.site_url, self.username, self.app_password]):
            raise ValueError("WordPress credentials not configured. Set WP_SITE_URL, WP_USERNAME, WP_APP_PASSWORD")
        
        # Create auth header
        credentials = f"{self.username}:{self.app_password}"
        token = base64.b64encode(credentials.encode()).decode()
        self.headers = {
            'Authorization': f'Basic {token}',
            'Content-Type': 'application/json'
        }
        
        self.api_base = f"{self.site_url}/wp-json"
        logger.info(f"Initialized WordPress client for {self.site_url}")
    
    def _request(self, method: str, endpoint: str, data: dict = None, params: dict = None) -> dict:
        """Make API request with error handling."""
        url = f"{self.api_base}{endpoint}"
        
        try:
            response = requests.request(
                method=method,
                url=url,
                headers=self.headers,
                json=data,
                params=params,
                timeout=30
            )
            
            if response.status_code >= 400:
                logger.error(f"API error {response.status_code}: {response.text}")
                response.raise_for_status()
            
            return response.json() if response.text else {}
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Request failed: {str(e)}")
            raise
    
    def create_post(self, title: str, content: str, status: str = 'draft', 
                    categories: list = None, tags: list = None, meta: dict = None) -> dict:
        """Create a new post."""
        data = {
            'title': title,
            'content': content,
            'status': status,
        }
        
        if categories:
            data['categories'] = categories
        if tags:
            data['tags'] = tags
        if meta:
            data['meta'] = meta
        
        result = self._request('POST', '/wp/v2/posts', data)
        logger.info(f"Created post: {result.get('id')} - {title}")
        return result
    
    def create_page(self, title: str, content: str, status: str = 'draft',
                    parent: int = None, template: str = None, meta: dict = None) -> dict:
        """Create a new page."""
        data = {
            'title': title,
            'content': content,
            'status': status,
        }
        
        if parent:
            data['parent'] = parent
        if template:
            data['template'] = template
        if meta:
            data['meta'] = meta
        
        result = self._request('POST', '/wp/v2/pages', data)
        logger.info(f"Created page: {result.get('id')} - {title}")
        return result
    
    def create_geodirectory_listing(self, listing_data: dict) -> dict:
        """Create a GeoDirectory listing."""
        # Map common fields to GeoDirectory format
        data = {
            'title': listing_data.get('post_title') or listing_data.get('name') or listing_data.get('full_name'),
            'content': listing_data.get('post_content', ''),
            'status': listing_data.get('post_status', 'publish'),
        }
        
        # Add GeoDirectory fields
        gd_fields = ['street', 'city', 'region', 'zip', 'country', 'latitude', 'longitude',
                     'phone', 'email', 'website', 'facebook', 'twitter', 'instagram']
        
        for field in gd_fields:
            if field in listing_data:
                data[field] = listing_data[field]
        
        # Handle categories
        if listing_data.get('post_category'):
            data['post_category'] = listing_data['post_category']
        
        # Try GeoDirectory REST endpoint
        try:
            result = self._request('POST', '/geodir/v2/places', data)
        except:
            # Fallback to standard posts endpoint with custom post type
            result = self._request('POST', '/wp/v2/gd_place', data)
        
        logger.info(f"Created listing: {result.get('id')} - {data.get('title')}")
        return result
    
    def get_categories(self, taxonomy: str = 'category', post_type: str = None) -> list:
        """Get categories/taxonomies."""
        endpoint = f'/wp/v2/{taxonomy}'
        params = {'per_page': 100}
        
        if post_type:
            params['post_type'] = post_type
        
        return self._request('GET', endpoint, params=params)
    
    def get_geodirectory_categories(self) -> list:
        """Get GeoDirectory place categories."""
        try:
            return self._request('GET', '/geodir/v2/categories', params={'per_page': 100})
        except:
            return self._request('GET', '/wp/v2/gd_placecategory', params={'per_page': 100})
    
    def bulk_import(self, items: list, item_type: str = 'post', 
                    batch_size: int = 10, delay: float = 0.5) -> dict:
        """Import multiple items with progress tracking."""
        results = {
            'success': [],
            'failed': [],
            'total': len(items)
        }
        
        for i, item in enumerate(items):
            try:
                if item_type == 'post':
                    result = self.create_post(**item)
                elif item_type == 'page':
                    result = self.create_page(**item)
                elif item_type == 'listing':
                    result = self.create_geodirectory_listing(item)
                else:
                    raise ValueError(f"Unknown item type: {item_type}")
                
                results['success'].append({
                    'id': result.get('id'),
                    'title': item.get('title') or item.get('post_title') or item.get('name'),
                    'link': result.get('link')
                })
                
            except Exception as e:
                results['failed'].append({
                    'item': item,
                    'error': str(e)
                })
                logger.error(f"Failed to import item {i+1}: {str(e)}")
            
            # Progress logging
            if (i + 1) % batch_size == 0:
                logger.info(f"Progress: {i+1}/{len(items)} items processed")
            
            # Rate limiting
            time.sleep(delay)
        
        logger.info(f"Import complete: {len(results['success'])} success, {len(results['failed'])} failed")
        return results
    
    def upload_media(self, file_path: str, title: str = None) -> dict:
        """Upload media file to WordPress."""
        filename = os.path.basename(file_path)
        
        with open(file_path, 'rb') as f:
            file_data = f.read()
        
        headers = self.headers.copy()
        headers['Content-Type'] = 'image/jpeg'  # Adjust based on file type
        headers['Content-Disposition'] = f'attachment; filename="{filename}"'
        
        response = requests.post(
            f"{self.api_base}/wp/v2/media",
            headers=headers,
            data=file_data,
            timeout=60
        )
        
        response.raise_for_status()
        result = response.json()
        
        logger.info(f"Uploaded media: {result.get('id')} - {filename}")
        return result

def main():
    parser = argparse.ArgumentParser(description='WordPress REST API Client')
    parser.add_argument('--action', required=True,
                        choices=['create_post', 'create_page', 'create_listing', 
                                'bulk_import', 'get_categories', 'get_posts'],
                        help='Action to perform')
    parser.add_argument('--title', help='Post/page title')
    parser.add_argument('--content', help='Post/page content (HTML)')
    parser.add_argument('--status', default='draft', help='Post status')
    parser.add_argument('--data', help='JSON file with data')
    parser.add_argument('--type', default='post', help='Content type for bulk import')
    parser.add_argument('--output', help='Output file for results')
    parser.add_argument('--post-type', help='Post type for category listing')
    parser.add_argument('--batch-size', type=int, default=10, help='Batch size for imports')
    
    args = parser.parse_args()
    
    # Ensure log directory exists
    Path('.tmp/logs').mkdir(parents=True, exist_ok=True)
    
    try:
        client = WordPressClient()
        
        if args.action == 'create_post':
            result = client.create_post(
                title=args.title,
                content=args.content,
                status=args.status
            )
            print(f"✓ Created post: {result.get('link')}")
            
        elif args.action == 'create_page':
            result = client.create_page(
                title=args.title,
                content=args.content,
                status=args.status
            )
            print(f"✓ Created page: {result.get('link')}")
            
        elif args.action == 'create_listing':
            if not args.data:
                raise ValueError("--data required for create_listing")
            with open(args.data, 'r') as f:
                listing_data = json.load(f)
            result = client.create_geodirectory_listing(listing_data)
            print(f"✓ Created listing: {result.get('link')}")
            
        elif args.action == 'bulk_import':
            if not args.data:
                raise ValueError("--data required for bulk_import")
            with open(args.data, 'r') as f:
                items = json.load(f)
            
            results = client.bulk_import(
                items=items,
                item_type=args.type,
                batch_size=args.batch_size
            )
            
            if args.output:
                with open(args.output, 'w') as f:
                    json.dump(results, f, indent=2)
            
            print(f"\n{'='*50}")
            print(f"BULK IMPORT COMPLETE")
            print(f"{'='*50}")
            print(f"Success: {len(results['success'])}")
            print(f"Failed: {len(results['failed'])}")
            print(f"{'='*50}\n")
            
        elif args.action == 'get_categories':
            if args.post_type == 'gd_place':
                categories = client.get_geodirectory_categories()
            else:
                categories = client.get_categories(post_type=args.post_type)
            
            for cat in categories:
                print(f"  {cat.get('id')}: {cat.get('name')}")
            
    except Exception as e:
        logger.error(f"Operation failed: {str(e)}", exc_info=True)
        raise

if __name__ == '__main__':
    main()
