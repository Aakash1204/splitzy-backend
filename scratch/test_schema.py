import json
from src.image_to_text.image import BankStatementAnalysisResponse

sample_json = '''{
  "meta": {
    "statement_id": "stmt_2024_10_01",
    "currency_code": "INR",
    "currency_symbol": "₹",
    "period": "2024-10",
    "period_label": "October 2024",
    "month_short": "October"
  },
  "monthly_expenses": {
    "debit_count": 42,
    "total_outflow": 38400.0,
    "source_note": "Recorded across statement",
    "daily_average": 1238.0,
    "peak_spend": {
      "date": "2024-10-14",
      "date_label": "Oct 14",
      "amount": 6800.0
    }
  },
  "category_breakdown": {
    "active_buckets_count": 5,
    "total_outflow": 38400.0,
    "budget_limit": 45000.0,
    "budget_status": "IN_BUDGET",
    "categories": [
      {
        "id": "food",
        "name": "Food",
        "amount": 12288.0,
        "percentage": 32,
        "color_hex": "#B8A9FA"
      },
      {
        "id": "rent_bills",
        "name": "Rent/Bills",
        "amount": 10752.0,
        "percentage": 28,
        "color_hex": "#8EC5FC"
      },
      {
        "id": "travel",
        "name": "Travel",
        "amount": 6912.0,
        "percentage": 18,
        "color_hex": "#6EE7B7"
      },
      {
        "id": "shopping",
        "name": "Shopping",
        "amount": 5376.0,
        "percentage": 14,
        "color_hex": "#FCA5A5"
      },
      {
        "id": "other_utilities_subscriptions",
        "name": "Other Utilities & Subscriptions",
        "amount": 3072.0,
        "percentage": 8,
        "color_hex": "#FDE047"
      }
    ]
  },
  "top_merchants": {
    "period_badge": "October",
    "sort_by": "OUTFLOW_VOLUME",
    "items": [
      {
        "rank": 1,
        "merchant_id": "m_swiggy",
        "name": "Swiggy",
        "icon_key": "utensils",
        "visit_count": 18,
        "total_amount": 7840.0
      },
      {
        "rank": 2,
        "merchant_id": "m_blinkit",
        "name": "Blinkit",
        "icon_key": "shopping_bag",
        "visit_count": 22,
        "total_amount": 5620.0
      },
      {
        "rank": 3,
        "merchant_id": "m_blue_tokai",
        "name": "Blue Tokai",
        "icon_key": "coffee",
        "visit_count": 14,
        "total_amount": 3500.0
      },
      {
        "rank": 4,
        "merchant_id": "m_uber",
        "name": "Uber",
        "icon_key": "car",
        "visit_count": 11,
        "total_amount": 2950.0
      },
      {
        "rank": 5,
        "merchant_id": "m_bookmyshow",
        "name": "BookMyShow",
        "icon_key": "ticket",
        "visit_count": 3,
        "total_amount": 1800.0
      }
    ]
  },
  "spending_trends": {
    "range": "6M",
    "range_label": "Trailing 6 Months",
    "available_ranges": ["3M", "6M"],
    "highlighted_amount": 38400.0,
    "data_points": [
      { "period": "2024-05", "label": "May", "amount": 32500.0, "is_current": false },
      { "period": "2024-06", "label": "Jun", "amount": 38500.0, "is_current": false },
      { "period": "2024-07", "label": "Jul", "amount": 33500.0, "is_current": false },
      { "period": "2024-08", "label": "Aug", "amount": 40000.0, "is_current": false },
      { "period": "2024-09", "label": "Sep", "amount": 33500.0, "is_current": false },
      { "period": "2024-10", "label": "Oct", "amount": 38400.0, "is_current": true }
    ]
  }
}'''

parsed = BankStatementAnalysisResponse.model_validate_json(sample_json)
print("=== NEW SCHEMA VALIDATION SUCCESS ===")
print("Statement ID:", parsed.meta.statement_id)
print("Month Short:", parsed.meta.month_short)
print("Monthly Outflow:", parsed.monthly_expenses.total_outflow)
print("Debit Count:", parsed.monthly_expenses.debit_count)
print("Peak Spend:", parsed.monthly_expenses.peak_spend.model_dump())
print("Category Outflow:", parsed.category_breakdown.total_outflow)
print("Categories Count:", len(parsed.category_breakdown.categories))
print("Top Merchants Count:", len(parsed.top_merchants.items))
print("Top Merchant 1:", parsed.top_merchants.items[0].name, parsed.top_merchants.items[0].icon_key)
print("Trends Points:", len(parsed.spending_trends.data_points))
