"""Scope of the ordinary operating-company valuation; no financial-sector model."""
import re

SCOPE_NOTICE = (
    'For ordinary operating companies only. Banks, insurers, REITs (including '
    'mortgage REITs), lenders, brokerages, investment funds, ETFs and other '
    'financial businesses cannot be valued in this app. Their capital, debt '
    'and cash-flow models differ from this corporate FCFF model. ETFs may '
    'still appear as portfolio holdings.'
)
COMPANY_TYPES = {
    'unclassified': 'Not yet classified',
    'ordinary': 'Ordinary operating company',
    'bank': 'Bank or lender — unsupported',
    'insurer': 'Insurer — unsupported',
    'reit': 'REIT or mortgage REIT — unsupported',
    'financial': 'Other financial business — unsupported',
    'fund': 'Fund or ETF — unsupported',
}


def scope_error(company):
    """Check supplied classification/SIC. This is not a ticker classification service."""
    category = company.get('company_type')
    sic = str(company.get('sic', '')).strip()
    if sic and (not sic.isdigit() or not 100 <= int(sic) <= 9999):
        return 'Invalid SEC SIC industry code; review the company classification.'
    if sic and 6000 <= int(sic) <= 6999:
        return 'Unsupported financial/real-estate sector (SEC SIC '+sic+'). '+SCOPE_NOTICE
    industry = str(company.get('sicDescription', company.get('industry', '')))
    if re.search(r'\b(banks?|banking|insurance|insurers?|REITs?|real estate investment trusts?|investment funds?|investment companies|security brokers?|mortgage)\b', industry, re.I):
        return 'Unsupported industry classification. '+SCOPE_NOTICE
    if category is not None and category != 'ordinary':
        return 'Unsupported or unclassified company type. '+SCOPE_NOTICE
    if category == 'ordinary':
        return None
    # Backward compatibility for the existing, explicitly labeled frozen examples.
    # New imports require an explicit classification in the UI and SEC loader.
    if company.get('engine') == 'cohr_project1' and company.get('ticker') == 'COHR':
        return None
    if (company.get('ticker') in ('MSFT', 'AAPL', 'NVDA')
            and company.get('provenance', {}).get('data_type') == 'synthetic'):
        return None
    return 'Company type is unclassified. Confirm an ordinary operating company before valuation.'
