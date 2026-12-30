"""Send two example grants to the running web service."""

import requests
import sys

base_url = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:9696"
url = f"{base_url}/predict"

grants = {
    "Large company, partner in a collaborative project": {
        "enterprise_size": "Large",
        "product_type": "Collaborative R&D",
        "sector": "Manufacturing, Materials & Mobility",
        "region": "South West",
        "is_lead": "No",
        "award_offered": 150000,
        "total_costs": 300000,
        "start_date": "2025-04-01",
        "end_date": "2027-03-31",
        "partners": 4,
    },
    "Small firm, feasibility study on its own": {
        "enterprise_size": "Micro/Small",
        "product_type": "Feasibility Studies",
        "sector": "Responsive",
        "region": "South West",
        "is_lead": "Yes",
        "award_offered": 50000,
        "total_costs": 70000,
        "start_date": "2025-04-01",
        "end_date": "2025-12-31",
        "partners": 1,
    },
}

for name, grant in grants.items():
    response = requests.post(url, json=grant)
    response.raise_for_status()
    print(name)
    print(" ", response.json())
