# Credit System Changes

## New Credit Packages (EUR pricing)

| Package | Credits | Price | Price per Credit |
|---------|---------|-------|------------------|
| pack_30 | 30 | €30.00 | €1.00 |
| pack_60 | 60 | €60.00 | €1.00 |
| pack_100 | 100 | €100.00 | €1.00 |
| pack_500 | 500 | €500.00 | €1.00 |
| pack_1000 | 1000 | €1000.00 | €1.00 |

## API Endpoints

### New/Updated Endpoints:
- `GET /api/stripe/credit-packages` - Get available credit packages
- `POST /api/stripe/buy-credits` - Purchase credits (replaces old endpoints)

### Changes Made:
1. **Removed subscriptions** - Now only credit-based purchases
2. **EUR currency** - All prices in Euros instead of USD
3. **Simplified pricing** - €1 = 1 credit, no bonus credits
4. **Cleaner API** - Single endpoint for credit purchases

### Frontend Integration:
```javascript
// Get available packages
const response = await fetch('/api/stripe/credit-packages');
const { credit_packages } = await response.json();

// Buy credits
const response = await fetch('/api/stripe/buy-credits', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ package: 'pack_100' })
});
const { checkout_url } = await response.json();
window.location.href = checkout_url;
```
