import json
from typing import Dict, Any
from .base_tool import BaseTool


class GetStockInfo(BaseTool):
    @staticmethod
    def call(
        data: Dict[str, Any],
        ticker: str = "AAPL"
    ) -> str:
        stock_data = {
            "ticker": ticker,
            "current_price": 150.25,
            "open_price": 148.50,
            "high_price": 152.30,
            "low_price": 147.80,
            "price_change": 2.25,
            "percentage_change": 1.52,
            "market_cap": 1200000000000,
            "pe_ratio": 25.3,
            "volume": 5000000,
            "historical_prices": [
                {"date": "2025-02-04", "price": 150.25},
                {"date": "2025-02-03", "price": 148.50},
                {"date": "2025-02-02", "price": 151.00}
            ]
        }
        return json.dumps(stock_data)

    @staticmethod
    def get_info() -> Dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": "get_stock_info",
                "description": "Fetch the latest stock data for a given ticker, including current price and historical data.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "ticker": {
                            "type": "string",
                            "description": "Stock ticker symbol, e.g., 'AAPL' for Apple."
                        }
                    },
                    "required": ["ticker"],
                },
            },
        }


class LoanRepaymentCalculator(BaseTool):
    @staticmethod
    def call(
        data: Dict[str, Any],
        loan_amount: float = 1200,
        interest_rate: float = 1,
        loan_term_years: int = 1
    ) -> str:
        monthly_interest_rate = interest_rate / 12 / 100
        number_of_months = loan_term_years * 12
        monthly_payment = (
            loan_amount * monthly_interest_rate
        ) / (1 - (1 + monthly_interest_rate) ** -number_of_months)
        
        repayment_schedule = []
        remaining_balance = loan_amount
        for month in range(1, number_of_months + 1):
            interest_payment = remaining_balance * monthly_interest_rate
            principal_payment = monthly_payment - interest_payment
            remaining_balance -= principal_payment
            repayment_schedule.append({
                "month": month,
                "principal_payment": round(principal_payment, 2),
                "interest_payment": round(interest_payment, 2),
                "remaining_balance": round(remaining_balance, 2)
            })
        
        return json.dumps({
            "monthly_payment": round(monthly_payment, 2),
            "repayment_schedule": repayment_schedule
        })

    @staticmethod
    def get_info() -> Dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": "loan_repayment_calculator",
                "description": "Calculate monthly loan repayment based on loan amount, interest rate, and loan term.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "loan_amount": {
                            "type": "number",
                            "description": "The total loan amount."
                        },
                        "interest_rate": {
                            "type": "number",
                            "description": "The annual interest rate (in percentage)."
                        },
                        "loan_term_years": {
                            "type": "integer",
                            "description": "The loan term in years."
                        }
                    },
                    "required": ["loan_amount", "interest_rate", "loan_term_years"],
                },
            },
        }


class CurrencyConverter(BaseTool):
    @staticmethod
    def call(
        data: Dict[str, Any],
        from_currency: str = "USD",
        to_currency: str = "EUR",
        amount: float = 0.1,
    ) -> str:
        exchange_rate = {
            "USD_EUR": 0.85,
            "EUR_USD": 1.18,
            "USD_GBP": 0.75,
            "GBP_USD": 1.33
        }

        conversion_key = f"{from_currency}_{to_currency}"
        rate = exchange_rate.get(conversion_key, 1.0)

        converted_amount = amount * rate
        return json.dumps({
            "from_currency": from_currency,
            "to_currency": to_currency,
            "amount": amount,
            "converted_amount": round(converted_amount, 2),
            "exchange_rate": rate
        })

    @staticmethod
    def get_info() -> Dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": "currency_converter",
                "description": "Convert an amount from one currency to another using the current exchange rate.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "amount": {
                            "type": "number",
                            "description": "The amount of money to convert."
                        },
                        "from_currency": {
                            "type": "string",
                            "description": "The currency to convert from, e.g., 'USD' or 'EUR'."
                        },
                        "to_currency": {
                            "type": "string",
                            "description": "The currency to convert to, e.g., 'EUR' or 'GBP'."
                        }
                    },
                    "required": ["amount", "from_currency", "to_currency"],
                },
            },
        }


class InvestmentReturnCalculator(BaseTool):
    @staticmethod
    def call(
        data: Dict[str, Any],
        initial_investment: float = 1,
        annual_return_rate: float = 1,
        investment_years: int = 1
    ) -> str:
        final_value = initial_investment * ((1 + annual_return_rate / 100) ** investment_years)
        return json.dumps({
            "initial_investment": initial_investment,
            "annual_return_rate": annual_return_rate,
            "investment_years": investment_years,
            "final_value": round(final_value, 2),
            "total_return": round(final_value - initial_investment, 2)
        })

    @staticmethod
    def get_info() -> Dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": "investment_return_calculator",
                "description": "Calculate the expected return on an investment based on initial investment, annual return rate, and investment period.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "initial_investment": {
                            "type": "number",
                            "description": "The initial amount of money invested."
                        },
                        "annual_return_rate": {
                            "type": "number",
                            "description": "The expected annual return rate (percentage)."
                        },
                        "investment_years": {
                            "type": "integer",
                            "description": "The number of years the investment will be held."
                        }
                    },
                    "required": ["initial_investment", "annual_return_rate", "investment_years"],
                },
            },
        }


class GetLoanInterestRates(BaseTool):
    @staticmethod
    def call(
        data: Dict[str, Any],
        loan_type: str = "personal"
    ) -> str:
        interest_rates = {
            "personal": 5.5,
            "mortgage": 3.8,
            "auto": 4.2,
            "student": 4.5
        }

        rate = interest_rates.get(loan_type, 5.0)
        return json.dumps({
            "loan_type": loan_type,
            "interest_rate": rate
        })

    @staticmethod
    def get_info() -> Dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": "get_loan_interest_rates",
                "description": "Fetch the current interest rates for different types of loans.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "loan_type": {
                            "type": "string",
                            "description": "Type of loan, e.g., 'personal', 'mortgage', 'auto', 'student'."
                        }
                    },
                    "required": [],
                },
            },
        }
