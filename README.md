# 🛡️ AllergenShield — AI Food Allergy Warning API

A safety-critical API that detects **hidden allergens** in ingredient lists.  
Covers FDA Big 9 + EU 14 allergens with 150+ alternate chemical/trade names.

## 🚀 Quick Start

```bash
pip install -r requirements.txt
python main.py
# API runs at http://localhost:8000
# Docs at http://localhost:8000/docs
```

### Example Request
```bash
curl -X POST http://localhost:8000/api/v1/analyze \
  -H 'Content-Type: application/json' \
  -d '{"text": "water, casein, semolina, tahini", "user_allergens": ["milk"]}'
```

### Example Response
```json
{
  "success": true,
  "data": {
    "allergens_found": {"milk": ["casein"], "wheat": ["semolina"], "sesame": ["tahini"]},
    "personal_alerts": ["⚠️ DANGER: Contains milk — you are allergic!"],
    "risk_level": "HIGH",
    "allergen_count": 3
  }
}
```

## 📊 Why Pay for AllergenShield?

| Problem | Impact |
|---|---|
| 32M Americans have food allergies | Life-threatening reactions from hidden ingredients |
| "Casein" doesn't say "milk" on the label | Our DB maps 150+ hidden names to 14 allergen groups |
| Restaurant menus lack allergen info | Batch API scans entire menus in one call |
| Regulatory compliance (FDA/EU) | Auto-generate allergen declarations |

## 💰 Pricing

| Feature | Free | Pro ($29/mo) | Enterprise ($199/mo) |
|---|---|---|---|
| Allergen detection (14 groups) | ✅ | ✅ | ✅ |
| Hidden name matching (150+) | ✅ | ✅ | ✅ |
| API requests/month | 50 | 5,000 | Unlimited |
| Batch analysis (multi-item) | ❌ | ✅ (100/batch) | ✅ (1000/batch) |
| Personal allergy profiles | 1 | 50 | Unlimited |
| Cross-contamination detection | ❌ | ✅ | ✅ |
| Webhook alerts | ❌ | ❌ | ✅ |
| SLA & priority support | ❌ | ❌ | ✅ |
| On-premise deployment | ❌ | ❌ | ✅ |

## 🎯 Target Customers
- **Food delivery apps** — allergen warnings at checkout
- **Restaurant POS systems** — menu allergen compliance
- **Grocery e-commerce** — product page allergen badges
- **Health/diet apps** — user safety features
- **Food manufacturers** — label compliance automation

## 🧪 Run Tests
```bash
pytest test_main.py -v
```

## License
BSL 1.1 — Free for non-production use. Production use requires a paid license.
