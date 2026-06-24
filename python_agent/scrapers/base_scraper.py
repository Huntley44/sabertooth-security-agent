from abc import ABC, abstractmethod
import requests
from datetime import datetime
from typing import List, Dict
import logging

logger = logging.getLogger(__name__)

class BaseScraper(ABC):
    """Base class for all platform scrapers"""
    
    def __init__(self, api_key: str, platform_name: str):
        self.api_key = api_key
        self.platform_name = platform_name
        self.session = requests.Session()
        self.session.timeout = 60
    
    @abstractmethod
    def search_contracts(self, keywords: List[str]) -> List[Dict]:
        """Search for contracts on the platform"""
        pass
    
    @abstractmethod
    def get_contract_details(self, contract_id: str) -> Dict:
        """Get detailed information about a specific contract"""
        pass
    
    @abstractmethod
    def validate_contract(self, contract: Dict) -> bool:
        """Validate if contract meets criteria"""
        pass
    
    def normalize_contract(self, contract: Dict) -> Dict:
        """Normalize contract data to standard format"""
        return {
            'title': contract.get('title', ''),
            'description': contract.get('description', ''),
            'platform': self.platform_name,
            'platform_contract_id': contract.get('id', ''),
            'budget': float(contract.get('budget', 0)),
            'scope': self._determine_scope(contract.get('budget', 0)),
            'client_name': contract.get('client_name', ''),
            'client_rating': float(contract.get('client_rating', 0)),
            'requirements': contract.get('requirements', ''),
            'skills_required': contract.get('skills_required', ''),
            'url': contract.get('url', ''),
            'score': self._calculate_score(contract),
            'scrape_timestamp': datetime.utcnow().isoformat()
        }
    
    def _determine_scope(self, budget: float) -> str:
        """Determine project scope based on budget"""
        if budget < 1000:
            return 'small'
        elif budget < 5000:
            return 'medium'
        else:
            return 'large'
    
    def _calculate_score(self, contract: Dict) -> float:
        """Calculate AI relevance score (0-100)"""
        score = 50  # Base score
        
        # Budget factor
        budget = contract.get('budget', 0)
        if budget > 5000:
            score += 15
        elif budget > 2000:
            score += 10
        
        # Client rating factor
        rating = contract.get('client_rating', 0)
        if rating >= 4.8:
            score += 20
        elif rating >= 4.5:
            score += 15
        elif rating >= 4.0:
            score += 10
        
        # Description length/completeness
        desc_length = len(contract.get('description', ''))
        if desc_length > 500:
            score += 10
        elif desc_length > 200:
            score += 5
        
        return min(score, 100)
    
    def close(self):
        """Close session"""
        self.session.close()
