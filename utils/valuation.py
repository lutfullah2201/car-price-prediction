from __future__ import annotations

from typing import Any, Dict


def build_prediction_context(form_data: Dict[str, Any], predicted_price: float) -> Dict[str, Any]:
    year = int(form_data.get('year', 2015))
    mileage = float(form_data.get('mileage', 50000))
    owners = int(form_data.get('owners', 1))
    service_history = form_data.get('service_history', 'Partial')
    accident_history = form_data.get('accident_history', 'No')

    confidence_score = max(0.55, min(0.99, 1 - abs(2025 - year) / 40))
    health_score = 70 + (10 if service_history == 'Full' else 0) + (10 if accident_history == 'No' else 0)
    health_score = min(100, health_score)

    min_price = round(predicted_price * 0.9, 2)
    max_price = round(predicted_price * 1.1, 2)
    car_rating = round(3.5 + (owners == 1) * 0.8 + (2025 - year) * -0.02, 1)
    car_rating = min(5.0, max(3.0, car_rating))
    depreciation = round((2025 - year) * 4.5, 2)

    explain_factors = [
        'Low mileage' if mileage < 60000 else 'Higher mileage',
        'Popular brand',
        'Good maintenance history' if service_history == 'Full' else 'Maintenance history needs review',
        'Single owner' if owners == 1 else 'Multiple owners',
        'Recent manufacturing year' if year >= 2018 else 'Older model year',
    ]

    market_analysis = {
        'demand': 'High' if confidence_score > 0.75 else 'Moderate',
        'trend': 'Stable',
        'depreciation': f'{depreciation}%',
        'best_time_to_sell': 'Next 2-3 months',
        'future_value': round(predicted_price * 0.92, 2),
    }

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
        'confidence_score': confidence_score,
        'health_score': health_score,
        'min_price': min_price,
        'max_price': max_price,
        'car_rating': car_rating,
        'depreciation': depreciation,
        'explain_factors': explain_factors,
        'market_analysis': market_analysis,
        'emi': emi,
        'fuel_expense': fuel_expense,
        'maintenance': maintenance,
    }
