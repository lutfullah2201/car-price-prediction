from __future__ import annotations

from typing import Any, Dict


def build_prediction_context(
    form_data: Dict[str, Any],
    predicted_price: float,
    price_error_margin: float,
) -> Dict[str, Any]:
    year = int(form_data.get('year', 2015))
    mileage = float(form_data.get('mileage', 50000))
    owners = int(form_data.get('owners', 1))
    service_history = form_data.get('service_history', 'Partial')
    accident_history = form_data.get('accident_history', 'No')

    health_score = 70 + (10 if service_history == 'Full' else 0) + (10 if accident_history == 'No' else 0)
    health_score = min(100, health_score)

    min_price = round(max(0, predicted_price - price_error_margin), 2)
    max_price = round(predicted_price + price_error_margin, 2)
    explain_factors = [
        'Low mileage' if mileage < 60000 else 'Higher mileage',
        'Good maintenance history' if service_history == 'Full' else 'Maintenance history needs review',
        'Single owner' if owners == 1 else 'Multiple owners',
        'Recent manufacturing year' if year >= 2018 else 'Older model year',
    ]

    emi = {
        'monthly_payment': round((predicted_price - 0.2 * predicted_price) * 0.08 / 12, 2),
        'total_interest': round((predicted_price - 0.2 * predicted_price) * 0.12, 2),
        'total_payable': round(predicted_price + (predicted_price - 0.2 * predicted_price) * 0.12, 2),
    }

    fuel_expense = {
        'monthly_cost': round((mileage / 12) * 1.2 if mileage else 0, 2),
        'annual_cost': round(mileage * 1.2 if mileage else 0, 2),
    }

    maintenance = {
        'service_cost': 12000,
        'insurance': 15000,
        'tyres': 8000,
        'repairs': 10000,
        'total': 45000,
    }

    return {
        'health_score': health_score,
        'min_price': min_price,
        'max_price': max_price,
        'explain_factors': explain_factors,
        'emi': emi,
        'fuel_expense': fuel_expense,
        'maintenance': maintenance,
    }
