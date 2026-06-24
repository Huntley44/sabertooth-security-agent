import requests
from typing import List, Dict
import logging
from .base_scraper import BaseScraper
from config import FIVERR_API_KEY, FIVERR_API_SECRET, SCRAPER_KEYWORDS

logger = logging.getLogger(__name__)

class FiverrScraper(BaseScraper):
    """Scraper for Fiverr gigs/services"""
    
    def __init__(self, api_key: str, api_secret: str):
        super().__init__(api_key=api_key, platform_name='fiverr')
        self.api_secret = api_secret
        self.base_url = 'https://www.fiverr.com/api/v1'
    
    def search_contracts(self, keywords: List[str]) -> List[Dict]:
        """Search for services on Fiverr
        Note: Fiverr API is limited, may need to use web scraping with Selenium
        """
        contracts = []
        
        try:
            # Fiverr API has limitations, this uses their search endpoint
            for keyword in keywords:
                search_url = f'{self.base_url}/search/gigs'
                headers = {'Authorization': f'Bearer {self.api_key}'}
                params = {
                    'query': keyword,
                    'sort': 'quality',
                    'limit': 50
                }
                
                response = requests.get(search_url, headers=headers, params=params, timeout=30)
                response.raise_for_status()
                data = response.json()
                
                for gig in data.get('gigs', []):
                    if self.validate_contract(gig):
                        normalized = self.normalize_contract(self._parse_fiverr_gig(gig))
                        contracts.append(normalized)
                
                logger.info(f"Found {len(data.get('gigs', []))} gigs for keyword: {keyword}")
        except Exception as e:
            logger.error(f"Error searching Fiverr: {e}")
        
        return contracts
    
    def get_contract_details(self, contract_id: str) -> Dict:
        """Get detailed information about a specific Fiverr gig"""
        try:
            details_url = f'{self.base_url}/gigs/{contract_id}'
            headers = {'Authorization': f'Bearer {self.api_key}'}
            
            response = requests.get(details_url, headers=headers, timeout=30)
            response.raise_for_status()
            return self._parse_fiverr_gig(response.json())
        except Exception as e:
            logger.error(f"Error fetching Fiverr gig {contract_id}: {e}")
            return {}
    
    def validate_contract(self, contract: Dict) -> bool:
        """Validate if Fiverr gig meets criteria"""
        # Fiverr gigs are service listings, not traditional contracts
        # Check if it's security-related
        title = contract.get('title', '').lower()
        description = contract.get('description', '').lower()
        full_text = title + ' ' + description
        
        security_keywords = ['security', 'audit', 'penetration', 'vulnerability', 'testing', 'hacking']
        if not any(keyword in full_text for keyword in security_keywords):
            return False
        
        # Check minimum rating
        if contract.get('seller_rating', 0) < 4.0:
            return False
        
        return True
    
    def _parse_fiverr_gig(self, gig: Dict) -> Dict:
        """Parse Fiverr gig data to standard format"""
        # Fiverr gigs are different from contracts, adapting to standard format
        seller = gig.get('seller', {})
        return {
            'id': gig.get('id'),
            'title': gig.get('title', ''),
            'description': gig.get('description', ''),
            'budget': float(gig.get('price_default', 0)) * 10,  # Fiverr base price multiplied
            'client_name': seller.get('display_name', ''),
            'client_rating': float(seller.get('rating', 0)),
            'requirements': gig.get('tags', []),
            'skills_required': ','.join(gig.get('tags', [])),
            'url': gig.get('url', ''),
            'seller_level': seller.get('level', ''),
            'reviews_count': gig.get('reviews_count', 0)
        }
