from flask import Flask, jsonify, request
from flask_cors import CORS
from datetime import datetime
import json
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
CORS(app)

# Mock data for demonstration
contracts_db = [
    {
        'id': '1',
        'title': 'Python Django Web Application',
        'platform': 'upwork',
        'budget': 5000,
        'scope': 'large',
        'description': 'Build a custom Django web application for inventory management',
        'score': 85,
        'status': 'pending',
        'created_at': datetime.now().isoformat()
    },
    {
        'id': '2',
        'title': 'Security Audit - Web Application',
        'platform': 'hackerone',
        'budget': 3000,
        'scope': 'medium',
        'description': 'Perform comprehensive security audit on proprietary web application',
        'score': 92,
        'status': 'pending',
        'created_at': datetime.now().isoformat()
    },
    {
        'id': '3',
        'title': 'Code Debugging Service',
        'platform': 'fiverr',
        'budget': 500,
        'scope': 'small',
        'description': 'Debug and fix issues in existing Node.js application',
        'score': 60,
        'status': 'pending',
        'created_at': datetime.now().isoformat()
    }
]

@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({
        'status': 'ok',
        'timestamp': datetime.now().isoformat(),
        'service': 'python-agent'
    })

@app.route('/api/contracts', methods=['GET'])
def get_contracts():
    """Get all contracts"""
    return jsonify(contracts_db)

@app.route('/api/contracts/<contract_id>/approve', methods=['POST'])
def approve_contract(contract_id):
    """Approve or reject a contract"""
    data = request.json
    
    for contract in contracts_db:
        if contract['id'] == contract_id:
            contract['status'] = 'approved' if data.get('approved') else 'rejected'
            contract['notes'] = data.get('notes', '')
            contract['updated_at'] = datetime.now().isoformat()
            return jsonify(contract)
    
    return jsonify({'error': 'Contract not found'}), 404

@app.route('/api/dashboard/stats', methods=['GET'])
def get_stats():
    """Get dashboard statistics"""
    total = len(contracts_db)
    pending = len([c for c in contracts_db if c['status'] == 'pending'])
    approved = len([c for c in contracts_db if c['status'] == 'approved'])
    rejected = len([c for c in contracts_db if c['status'] == 'rejected'])
    earnings = sum([c['budget'] for c in contracts_db if c['status'] == 'approved'])
    
    return jsonify({
        'total_contracts': total,
        'pending': pending,
        'approved': approved,
        'rejected': rejected,
        'earnings': earnings,
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/contracts', methods=['POST'])
def add_contract():
    """Add a new contract (for scrapers)"""
    data = request.json
    new_contract = {
        'id': str(len(contracts_db) + 1),
        'title': data.get('title'),
        'platform': data.get('platform'),
        'budget': data.get('budget'),
        'scope': data.get('scope'),
        'description': data.get('description'),
        'score': data.get('score', 50),
        'status': 'pending',
        'created_at': datetime.now().isoformat()
    }
    contracts_db.append(new_contract)
    return jsonify(new_contract), 201

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Not found'}), 404

@app.errorhandler(500)
def server_error(error):
    return jsonify({'error': 'Server error'}), 500

if __name__ == '__main__':
    port = int(os.getenv('PYTHON_PORT', 5000))
    print(f'🐍 Python Agent running on port {port}')
    app.run(debug=True, host='0.0.0.0', port=port)
