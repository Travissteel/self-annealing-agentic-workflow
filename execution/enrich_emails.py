"""
Email Enrichment Script
=======================
Enriches leads with email addresses using multiple providers.

Usage:
    python enrich_emails.py --input leads.json --output enriched_leads.json --provider anymailfinder

Providers:
    - anymailfinder: AnyMailFinder API (batch supported)
    - hunter: Hunter.io API
    - pattern: Pattern matching (first.last@domain.com)
"""

import argparse
import json
import os
import time
import logging
import re
from datetime import datetime
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
from dotenv import load_dotenv
import requests

# Load environment variables
load_dotenv()

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('.tmp/logs/enrich_emails.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Common email patterns
EMAIL_PATTERNS = [
    '{first}.{last}',
    '{first}{last}',
    '{f}{last}',
    '{first}',
    '{last}',
    '{first}_{last}',
    '{f}.{last}',
]

def extract_domain_from_website(website: str) -> str:
    """Extract domain from website URL."""
    if not website:
        return None
    
    # Remove protocol
    domain = re.sub(r'^https?://', '', website)
    # Remove www
    domain = re.sub(r'^www\.', '', domain)
    # Remove path
    domain = domain.split('/')[0]
    
    return domain.lower()

def generate_email_patterns(first_name: str, last_name: str, domain: str) -> list:
    """Generate possible email patterns."""
    if not all([first_name, last_name, domain]):
        return []
    
    first = first_name.lower().strip()
    last = last_name.lower().strip()
    f = first[0] if first else ''
    
    emails = []
    for pattern in EMAIL_PATTERNS:
        email = pattern.format(first=first, last=last, f=f) + f"@{domain}"
        emails.append(email)
    
    return emails

def verify_email_hunter(email: str) -> dict:
    """Verify email using Hunter.io."""
    api_key = os.getenv('HUNTER_API_KEY')
    if not api_key:
        return {'valid': None, 'provider': 'hunter', 'error': 'No API key'}
    
    try:
        response = requests.get(
            'https://api.hunter.io/v2/email-verifier',
            params={'email': email, 'api_key': api_key},
            timeout=10
        )
        data = response.json()
        
        if 'data' in data:
            return {
                'valid': data['data']['status'] == 'valid',
                'score': data['data'].get('score', 0),
                'provider': 'hunter'
            }
        return {'valid': None, 'provider': 'hunter', 'error': data.get('errors', 'Unknown error')}
    
    except Exception as e:
        return {'valid': None, 'provider': 'hunter', 'error': str(e)}

def find_email_anymailfinder(first_name: str, last_name: str, domain: str) -> dict:
    """Find email using AnyMailFinder."""
    api_key = os.getenv('ANYMAILFINDER_API_KEY')
    if not api_key:
        return {'email': None, 'provider': 'anymailfinder', 'error': 'No API key'}
    
    try:
        response = requests.post(
            'https://api.anymailfinder.com/v5.0/search/person.json',
            headers={'X-Api-Key': api_key},
            json={
                'first_name': first_name,
                'last_name': last_name,
                'domain': domain
            },
            timeout=30
        )
        data = response.json()
        
        if data.get('email'):
            return {
                'email': data['email'],
                'confidence': data.get('confidence', 'unknown'),
                'provider': 'anymailfinder',
                'verified': data.get('email_verified', False)
            }
        return {'email': None, 'provider': 'anymailfinder', 'error': data.get('error', 'Not found')}
    
    except Exception as e:
        return {'email': None, 'provider': 'anymailfinder', 'error': str(e)}

def find_emails_anymailfinder_batch(leads: list) -> list:
    """Find emails for multiple leads using AnyMailFinder batch endpoint."""
    api_key = os.getenv('ANYMAILFINDER_API_KEY')
    if not api_key:
        logger.error("ANYMAILFINDER_API_KEY not found")
        return leads
    
    # Prepare batch request
    batch_items = []
    lead_map = {}
    
    for i, lead in enumerate(leads):
        domain = extract_domain_from_website(lead.get('website', ''))
        if domain and lead.get('first_name') and lead.get('last_name'):
            batch_items.append({
                'first_name': lead['first_name'],
                'last_name': lead['last_name'],
                'domain': domain
            })
            lead_map[f"{lead['first_name']}_{lead['last_name']}_{domain}"] = i
    
    if not batch_items:
        logger.warning("No leads eligible for batch enrichment")
        return leads
    
    logger.info(f"Sending batch request for {len(batch_items)} leads")
    
    try:
        # AnyMailFinder batch endpoint (process in chunks of 100)
        chunk_size = 100
        all_results = []
        
        for i in range(0, len(batch_items), chunk_size):
            chunk = batch_items[i:i + chunk_size]
            
            response = requests.post(
                'https://api.anymailfinder.com/v5.0/search/person/bulk.json',
                headers={'X-Api-Key': api_key},
                json={'items': chunk},
                timeout=120
            )
            
            if response.status_code == 200:
                results = response.json().get('results', [])
                all_results.extend(results)
                logger.info(f"Batch chunk {i//chunk_size + 1}: {len(results)} results")
            else:
                logger.error(f"Batch request failed: {response.status_code} - {response.text}")
            
            # Rate limit between chunks
            if i + chunk_size < len(batch_items):
                time.sleep(1)
        
        # Map results back to leads
        for result in all_results:
            key = f"{result.get('first_name', '')}_{result.get('last_name', '')}_{result.get('domain', '')}"
            if key in lead_map and result.get('email'):
                idx = lead_map[key]
                leads[idx]['email'] = result['email']
                leads[idx]['email_verified'] = result.get('email_verified', False)
                leads[idx]['email_confidence'] = result.get('confidence', 'unknown')
                leads[idx]['email_source'] = 'anymailfinder'
        
        # Count enriched
        enriched_count = sum(1 for lead in leads if lead.get('email'))
        logger.info(f"Batch enrichment complete: {enriched_count}/{len(leads)} leads have emails")
        
    except Exception as e:
        logger.error(f"Batch enrichment failed: {str(e)}", exc_info=True)
    
    return leads

def enrich_lead_concurrent(lead: dict, providers: list) -> dict:
    """Enrich a single lead with email (for concurrent processing)."""
    if lead.get('email'):
        return lead  # Already has email
    
    domain = extract_domain_from_website(lead.get('website', ''))
    if not domain:
        return lead
    
    first_name = lead.get('first_name', '')
    last_name = lead.get('last_name', '')
    
    if not first_name or not last_name:
        # Try to extract from full_name
        full_name = lead.get('full_name', '')
        if full_name:
            parts = full_name.split(' ', 1)
            first_name = parts[0]
            last_name = parts[1] if len(parts) > 1 else ''
            lead['first_name'] = first_name
            lead['last_name'] = last_name
    
    if not first_name or not last_name:
        return lead
    
    # Try providers in order
    for provider in providers:
        if provider == 'anymailfinder':
            result = find_email_anymailfinder(first_name, last_name, domain)
            if result.get('email'):
                lead['email'] = result['email']
                lead['email_verified'] = result.get('verified', False)
                lead['email_source'] = 'anymailfinder'
                break
        
        elif provider == 'pattern':
            patterns = generate_email_patterns(first_name, last_name, domain)
            # In production, you'd verify these
            if patterns:
                lead['email'] = patterns[0]  # Most common pattern
                lead['email_verified'] = False
                lead['email_source'] = 'pattern_guess'
                break
    
    return lead

def main():
    parser = argparse.ArgumentParser(description='Enrich leads with email addresses')
    parser.add_argument('--input', required=True, help='Input JSON file with leads')
    parser.add_argument('--output', required=True, help='Output JSON file')
    parser.add_argument('--provider', default='anymailfinder', 
                        choices=['anymailfinder', 'hunter', 'pattern', 'all'],
                        help='Email provider to use')
    parser.add_argument('--batch', action='store_true', help='Use batch API (faster)')
    parser.add_argument('--workers', type=int, default=5, help='Concurrent workers for non-batch')
    
    args = parser.parse_args()
    
    # Ensure output directory exists
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    Path('.tmp/logs').mkdir(parents=True, exist_ok=True)
    
    # Load leads
    with open(args.input, 'r') as f:
        leads = json.load(f)
    
    logger.info(f"Loaded {len(leads)} leads from {args.input}")
    
    # Count leads needing enrichment
    needs_email = [l for l in leads if not l.get('email')]
    logger.info(f"{len(needs_email)} leads need email enrichment")
    
    if args.batch and args.provider == 'anymailfinder':
        # Use batch endpoint
        leads = find_emails_anymailfinder_batch(leads)
    else:
        # Use concurrent individual requests
        providers = [args.provider] if args.provider != 'all' else ['anymailfinder', 'pattern']
        
        with ThreadPoolExecutor(max_workers=args.workers) as executor:
            futures = {executor.submit(enrich_lead_concurrent, lead, providers): i 
                      for i, lead in enumerate(leads)}
            
            completed = 0
            for future in as_completed(futures):
                idx = futures[future]
                leads[idx] = future.result()
                completed += 1
                if completed % 50 == 0:
                    logger.info(f"Progress: {completed}/{len(leads)}")
    
    # Save results
    with open(args.output, 'w') as f:
        json.dump(leads, f, indent=2)
    
    # Summary
    total_with_email = sum(1 for l in leads if l.get('email'))
    verified_emails = sum(1 for l in leads if l.get('email_verified'))
    
    print(f"\n{'='*50}")
    print(f"ENRICHMENT COMPLETE")
    print(f"{'='*50}")
    print(f"Total leads: {len(leads)}")
    print(f"Leads with email: {total_with_email} ({total_with_email/len(leads)*100:.1f}%)")
    print(f"Verified emails: {verified_emails}")
    print(f"Output: {args.output}")
    print(f"{'='*50}\n")

if __name__ == '__main__':
    main()
