import requests
from typing import List, Dict
import logging
from base64 import b64encode
from .base_scraper import BaseScraper
from config import HACKERONE_USERNAME, HACKERONE_API_TOKEN, SCRAPER_KEYWORDS

logger = logging.getLogger(__name__)

class HackerOneScraper(BaseScraper):
    """Scraper for HackerOne bug bounty programs"""
    
    def __init__(self, username: str, api_token: str):
        super().__init__(api_key=api_token, platform_name='hackerone')
        self.username = username
        self.base_url = 'https://api.hackerone.com/v1'
        self.auth = self._setup_auth(username, api_token)
    
    def _setup_auth(self, username: str, api_token: str):
        """Setup basic auth for HackerOne API"""
        credentials = f"{username}:{api_token}"
        encoded = b64encode(credentials.encode()).decode()
        return f"Basic {encoded}"
    
    def search_contracts(self, keywords: List[str]) -> List[Dict]:
        """Search for active bug bounty programs on HackerOne"""
        contracts = []
        
        try:
            # Get all active programs
            programs_url = f'{self.base_url}/programs'
            headers = {'Authorization': self.auth}
            params = {
                'filter[state]': 'public_mode',
                'limit': 100
            }
            
            response = self.session.get(programs_url, headers=headers, params=params)
            response.raise_for_status()
            data = response.json()
            
            for program in data.get('data', []):
                if self.validate_contract(program):
                    normalized = self.normalize_contract(self._parse_hackerone_program(program))
                    contracts.append(normalized)
            
            logger.info(f"Found {len(data.get('data', []))} HackerOne programs")
        except Exception as e:
            logger.error(f"Error searching HackerOne: {e}")
        
        return contracts
    
    def get_contract_details(self, contract_id: str) -> Dict:
        """Get detailed information about a specific HackerOne program"""
        try:
            details_url = f'{self.base_url}/programs/{contract_id}'
            headers = {'Authorization': self.auth}
            
            response = self.session.get(details_url, headers=headers)
            response.raise_for_status()
            return self._parse_hackerone_program(response.json().get('data', {}))
        except Exception as e:
            logger.error(f"Error fetching HackerOne program {contract_id}: {e}")
            return {}
    
    def validate_contract(self, program: Dict) -> bool:
        """Validate if HackerOne program meets criteria"""
        # Only include public programs
        if program.get('state') != 'public_mode':
            return False
        
        # Check if it has active bounties
        if not program.get('offers_bounties', False):
            return False
        
        return True
    
    def _parse_hackerone_program(self, program: Dict) -> Dict:
        """Parse HackerOne program data to standard format"""
        attributes = program.get('attributes', {})
        
        # HackerOne doesn't have traditional budgets, use average bounty estimate
        average_bounty = attributes.get('average_bounty_lower_amount', 500) or 500
        
        return {
            'id': program.get('id'),
            'title': attributes.get('name', ''),
            'description': attributes.get('description', ''),
            'budget': float(average_bounty) * 2,  # Estimated total for the program
            'client_name': attributes.get('organization', {}).get('name', ''),
            'client_rating': float(attributes.get('weighted_criticality_rating', 3.0)),
            'requirements': attributes.get('vulnerability_requires', []),
            'skills_required': 'security testing, vulnerability disclosure, ethical hacking',
            'url': attributes.get('url', ''),
            'scope': attributes.get('scope', []),
            'submission_state': attributes.get('submission_state', ''),
            'minimum_bounty': float(attributes.get('minimum_bounty', 500)),
            'maximum_bounty': float(attributes.get('maximum_bounty', 50000))
        }
