import requests
from typing import List, Dict
import logging
from .base_scraper import BaseScraper
from config import UPWORK_CLIENT_ID, UPWORK_CLIENT_SECRET, SCRAPER_KEYWORDS

logger = logging.getLogger(__name__)

class UpworkScraper(BaseScraper):
    """Scraper for Upwork contracts"""
    
    def __init__(self, client_id: str, client_secret: str):
        super().__init__(api_key=client_id, platform_name='upwork')
        self.client_id = client_id
        self.client_secret = client_secret
        self.base_url = 'https://api.upwork.com/api'
        self.token = None
    
    def _get_token(self) -> str:
        """Get OAuth token from Upwork"""
        if self.token:
            return self.token
        
        try:
            # This is a simplified version - in production use proper OAuth2 flow
            auth_url = f'{self.base_url}/auth/v1/oauth2/token'
            payload = {
                'client_id': self.client_id,
                'client_secret': self.client_secret,
                'grant_type': 'client_credentials'
            }
            response = self.session.post(auth_url, json=payload)
            response.raise_for_status()
            self.token = response.json().get('access_token')
            return self.token
        except Exception as e:
            logger.error(f"Failed to get Upwork token: {e}")
            raise
    
    def search_contracts(self, keywords: List[str]) -> List[Dict]:
        """Search for contracts on Upwork"""
        contracts = []
        token = self._get_token()
        
        for keyword in keywords:
            try:
                search_url = f'{self.base_url}/jobs/v4/jobs'
                headers = {'Authorization': f'Bearer {token}'}
                params = {
                    'q': keyword,
                    'sort': 'recency',
                    'limit': 50
                }
                
                response = self.session.get(search_url, headers=headers, params=params)
                response.raise_for_status()
                data = response.json()
                
                for job in data.get('jobs', []):
                    if self.validate_contract(job):
                        normalized = self.normalize_contract(self._parse_upwork_job(job))
                        contracts.append(normalized)
                
                logger.info(f"Found {len(data.get('jobs', []))} contracts for keyword: {keyword}")
            except Exception as e:
                logger.error(f"Error searching Upwork for '{keyword}': {e}")
        
        return contracts
    
    def get_contract_details(self, contract_id: str) -> Dict:
        """Get detailed information about a specific Upwork contract"""
        try:
            token = self._get_token()
            details_url = f'{self.base_url}/jobs/v4/jobs/{contract_id}'
            headers = {'Authorization': f'Bearer {token}'}
            
            response = self.session.get(details_url, headers=headers)
            response.raise_for_status()
            return self._parse_upwork_job(response.json())
        except Exception as e:
            logger.error(f"Error fetching Upwork contract {contract_id}: {e}")
            return {}
    
    def validate_contract(self, contract: Dict) -> bool:
        """Validate if Upwork contract meets criteria"""
        # Check if contract has required fields
        if not contract.get('title') or not contract.get('description'):
            return False
        
        # Check budget
        budget = contract.get('budget')
        if not budget or budget < 500:  # Minimum budget threshold
            return False
        
        # Check if description contains security-related keywords
        description = (contract.get('description', '') + contract.get('title', '')).lower()
        security_keywords = ['security', 'audit', 'penetration', 'vulnerability', 'bug', 'exploit', 'hacking']
        if not any(keyword in description for keyword in security_keywords):
            return False
        
        return True
    
    def _parse_upwork_job(self, job: Dict) -> Dict:
        """Parse Upwork job data to standard format"""
        return {
            'id': job.get('id'),
            'title': job.get('title', ''),
            'description': job.get('description', ''),
            'budget': float(job.get('budget', {}).get('amount', 0)) if job.get('budget') else 0,
            'client_name': job.get('client', {}).get('company_name', ''),
            'client_rating': float(job.get('client', {}).get('rating', 0)) if job.get('client') else 0,
            'requirements': job.get('skills', []),
            'skills_required': ','.join(job.get('skills', [])),
            'url': f"https://www.upwork.com/jobs/{job.get('id')}",
            'type': job.get('type'),
            'duration': job.get('duration'),
            'experience_level': job.get('tier', '')
        }
