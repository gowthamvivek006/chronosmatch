"""Catalog of actively traded companies, ticker symbols, sectors, and reference prices."""
from typing import Dict, List, Optional


COMPANIES_DATA: List[Dict] = [
    # Top IT & Technology
    {
        "symbol": "INFY",
        "name": "Infosys Ltd",
        "sector": "Information Technology",
        "category": "NIFTY 50",
        "reference_price": 1850.00,
        "description": "Global leader in next-generation digital services and consulting."
    },
    {
        "symbol": "TCS",
        "name": "Tata Consultancy Services Ltd",
        "sector": "Information Technology",
        "category": "NIFTY 50",
        "reference_price": 4150.00,
        "description": "India's largest multinational IT services and consulting company."
    },
    {
        "symbol": "HCLTECH",
        "name": "HCL Technologies Ltd",
        "sector": "Information Technology",
        "category": "NIFTY 50",
        "reference_price": 1780.00,
        "description": "Leading global technology services and software enterprise."
    },
    {
        "symbol": "WIPRO",
        "name": "Wipro Ltd",
        "sector": "Information Technology",
        "category": "NIFTY 50",
        "reference_price": 540.00,
        "description": "Pioneering IT, consulting, and business process services provider."
    },
    {
        "symbol": "TECHM",
        "name": "Tech Mahindra Ltd",
        "sector": "Information Technology",
        "category": "NIFTY 50",
        "reference_price": 1620.00,
        "description": "Digital transformation, networking, and telecom IT solutions."
    },

    # Banking & Financial Services
    {
        "symbol": "HDFCBANK",
        "name": "HDFC Bank Ltd",
        "sector": "Banking & Financials",
        "category": "NIFTY 50",
        "reference_price": 1680.00,
        "description": "Largest private sector bank in India by market capitalization."
    },
    {
        "symbol": "ICICIBANK",
        "name": "ICICI Bank Ltd",
        "sector": "Banking & Financials",
        "category": "NIFTY 50",
        "reference_price": 1240.00,
        "description": "Leading Indian multinational bank and financial services provider."
    },
    {
        "symbol": "SBIN",
        "name": "State Bank of India",
        "sector": "Banking & Financials",
        "category": "NIFTY 50",
        "reference_price": 825.00,
        "description": "India's largest public sector bank and statutory corporation."
    },
    {
        "symbol": "KOTAKBANK",
        "name": "Kotak Mahindra Bank Ltd",
        "sector": "Banking & Financials",
        "category": "NIFTY 50",
        "reference_price": 1760.00,
        "description": "Prominent commercial banking, wealth management, and investment firm."
    },
    {
        "symbol": "AXISBANK",
        "name": "Axis Bank Ltd",
        "sector": "Banking & Financials",
        "category": "NIFTY 50",
        "reference_price": 1180.00,
        "description": "Third largest private sector bank offering broad financial solutions."
    },
    {
        "symbol": "INDUSINDBK",
        "name": "IndusInd Bank Ltd",
        "sector": "Banking & Financials",
        "category": "NIFTY 50",
        "reference_price": 1420.00,
        "description": "Specialized retail, commercial, and vehicle financing bank."
    },
    {
        "symbol": "BAJFINANCE",
        "name": "Bajaj Finance Ltd",
        "sector": "Banking & Financials",
        "category": "NIFTY 50",
        "reference_price": 7100.00,
        "description": "Premier non-banking financial company specializing in consumer credit."
    },
    {
        "symbol": "BAJAJFINSV",
        "name": "Bajaj Finserv Ltd",
        "sector": "Banking & Financials",
        "category": "NIFTY 50",
        "reference_price": 1720.00,
        "description": "Financial conglomerate spanning lending, asset management, and insurance."
    },
    {
        "symbol": "SHRIRAMFIN",
        "name": "Shriram Finance Ltd",
        "sector": "Banking & Financials",
        "category": "NIFTY 50",
        "reference_price": 3200.00,
        "description": "India's largest retail asset financing non-banking finance firm."
    },
    {
        "symbol": "LICI",
        "name": "Life Insurance Corp of India",
        "sector": "Banking & Financials",
        "category": "NIFTY 50",
        "reference_price": 980.00,
        "description": "India's largest public life insurance and investment corporation."
    },
    {
        "symbol": "JIOFIN",
        "name": "Jio Financial Services Ltd",
        "sector": "Banking & Financials",
        "category": "NIFTY Next 50",
        "reference_price": 340.00,
        "description": "Next-gen tech-driven financial services, payments, and wealth ecosystem."
    },

    # Energy, Oil & Utilities
    {
        "symbol": "RELIANCE",
        "name": "Reliance Industries Ltd",
        "sector": "Energy & Conglomerate",
        "category": "NIFTY 50",
        "reference_price": 2950.00,
        "description": "India's most valuable enterprise spanning energy, petrochemicals, retail, and 5G."
    },
    {
        "symbol": "ONGC",
        "name": "Oil & Natural Gas Corp Ltd",
        "sector": "Energy & Utilities",
        "category": "NIFTY 50",
        "reference_price": 290.00,
        "description": "Largest crude oil and natural gas exploration and production company."
    },
    {
        "symbol": "NTPC",
        "name": "NTPC Ltd",
        "sector": "Energy & Utilities",
        "category": "NIFTY 50",
        "reference_price": 410.00,
        "description": "India's premier power generation conglomerate driving renewable transition."
    },
    {
        "symbol": "POWERGRID",
        "name": "Power Grid Corp of India",
        "sector": "Energy & Utilities",
        "category": "NIFTY 50",
        "reference_price": 330.00,
        "description": "Central transmission utility delivering electricity across interstate grids."
    },
    {
        "symbol": "COALINDIA",
        "name": "Coal India Ltd",
        "sector": "Energy & Utilities",
        "category": "NIFTY 50",
        "reference_price": 490.00,
        "description": "World's single largest coal producer and vital energy supplier."
    },
    {
        "symbol": "BPCL",
        "name": "Bharat Petroleum Corp Ltd",
        "sector": "Energy & Utilities",
        "category": "NIFTY 50",
        "reference_price": 340.00,
        "description": "Maharatna oil refining and retail marketing giant."
    },

    # Automobile & Mobility
    {
        "symbol": "TATAMOTORS",
        "name": "Tata Motors Ltd",
        "sector": "Automobile",
        "category": "NIFTY 50",
        "reference_price": 940.00,
        "description": "Global automaker leading Indian electric vehicles, commercial vehicles, and JLR."
    },
    {
        "symbol": "MARUTI",
        "name": "Maruti Suzuki India Ltd",
        "sector": "Automobile",
        "category": "NIFTY 50",
        "reference_price": 11800.00,
        "description": "India's highest market share passenger vehicle manufacturer."
    },
    {
        "symbol": "MM",
        "name": "Mahindra & Mahindra Ltd",
        "sector": "Automobile",
        "category": "NIFTY 50",
        "reference_price": 2850.00,
        "description": "Pioneering Indian SUV maker and world's largest tractor producer."
    },
    {
        "symbol": "BAJAJAUTO",
        "name": "Bajaj Auto Ltd",
        "sector": "Automobile",
        "category": "NIFTY 50",
        "reference_price": 9850.00,
        "description": "World's third-largest motorcycle manufacturer and leading exporter."
    },
    {
        "symbol": "EICHERMOT",
        "name": "Eicher Motors Ltd",
        "sector": "Automobile",
        "category": "NIFTY 50",
        "reference_price": 4750.00,
        "description": "Maker of the iconic Royal Enfield middleweight premium motorcycles."
    },
    {
        "symbol": "HEROMOTOCO",
        "name": "Hero MotoCorp Ltd",
        "sector": "Automobile",
        "category": "NIFTY 50",
        "reference_price": 5100.00,
        "description": "World's largest two-wheeler manufacturer by unit volume."
    },

    # FMCG & Consumer Goods
    {
        "symbol": "ITC",
        "name": "ITC Ltd",
        "sector": "Consumer Goods & FMCG",
        "category": "NIFTY 50",
        "reference_price": 480.00,
        "description": "Diversified multi-business conglomerate spanning FMCG, hotels, and paper."
    },
    {
        "symbol": "HINDUNILVR",
        "name": "Hindustan Unilever Ltd",
        "sector": "Consumer Goods & FMCG",
        "category": "NIFTY 50",
        "reference_price": 2450.00,
        "description": "India's largest fast-moving consumer goods enterprise reaching 9/10 homes."
    },
    {
        "symbol": "NESTLEIND",
        "name": "Nestle India Ltd",
        "sector": "Consumer Goods & FMCG",
        "category": "NIFTY 50",
        "reference_price": 2350.00,
        "description": "Global food and beverage powerhouse behind Maggi, Nescafe, and KitKat."
    },
    {
        "symbol": "BRITANNIA",
        "name": "Britannia Industries Ltd",
        "sector": "Consumer Goods & FMCG",
        "category": "NIFTY 50",
        "reference_price": 5300.00,
        "description": "India's leading bakery, dairy, and snack brand company."
    },
    {
        "symbol": "TATACONSUM",
        "name": "Tata Consumer Products Ltd",
        "sector": "Consumer Goods & FMCG",
        "category": "NIFTY 50",
        "reference_price": 1120.00,
        "description": "Integrated food and beverage company (Tata Tea, Tetley, Tata Salt)."
    },
    {
        "symbol": "TITAN",
        "name": "Titan Company Ltd",
        "sector": "Retail & Lifestyle",
        "category": "NIFTY 50",
        "reference_price": 3450.00,
        "description": "Tata group lifestyle leader in jewelry (Tanishq), watches, and eyewear."
    },
    {
        "symbol": "ASIANPAINT",
        "name": "Asian Paints Ltd",
        "sector": "Consumer Goods & FMCG",
        "category": "NIFTY 50",
        "reference_price": 2950.00,
        "description": "India's largest and Asia's third largest paint and home decor company."
    },
    {
        "symbol": "TRENT",
        "name": "Trent Ltd",
        "sector": "Retail & Lifestyle",
        "category": "NIFTY 50",
        "reference_price": 7400.00,
        "description": "High-growth retail powerhouse operating Westside, Zudio, and Star Bazaar."
    },
    {
        "symbol": "ZOMATO",
        "name": "Zomato Ltd",
        "sector": "Consumer Tech",
        "category": "NIFTY Next 50",
        "reference_price": 260.00,
        "description": "India's premier online food delivery and quick-commerce (Blinkit) platform."
    },

    # Metals & Mining
    {
        "symbol": "TATASTEEL",
        "name": "Tata Steel Ltd",
        "sector": "Metals & Mining",
        "category": "NIFTY 50",
        "reference_price": 155.00,
        "description": "Among the top global steelmakers with extensive international operations."
    },
    {
        "symbol": "JSWSTEEL",
        "name": "JSW Steel Ltd",
        "sector": "Metals & Mining",
        "category": "NIFTY 50",
        "reference_price": 970.00,
        "description": "Flagship enterprise of JSW Group, India's leading integrated steel producer."
    },
    {
        "symbol": "HINDALCO",
        "name": "Hindalco Industries Ltd",
        "sector": "Metals & Mining",
        "category": "NIFTY 50",
        "reference_price": 680.00,
        "description": "World's largest aluminium rolling and recycling producer (Novelies subsidiary)."
    },

    # Pharmaceuticals & Healthcare
    {
        "symbol": "SUNPHARMA",
        "name": "Sun Pharma Industries Ltd",
        "sector": "Healthcare & Pharma",
        "category": "NIFTY 50",
        "reference_price": 1750.00,
        "description": "Fourth largest specialty generic pharmaceutical company globally."
    },
    {
        "symbol": "CIPLA",
        "name": "Cipla Ltd",
        "sector": "Healthcare & Pharma",
        "category": "NIFTY 50",
        "reference_price": 1550.00,
        "description": "Global pharmaceutical giant renowned for affordable respiratory treatments."
    },
    {
        "symbol": "DRREDDY",
        "name": "Dr. Reddy's Laboratories Ltd",
        "sector": "Healthcare & Pharma",
        "category": "NIFTY 50",
        "reference_price": 6500.00,
        "description": "Leading science-led multinational pharmaceutical business."
    },
    {
        "symbol": "APOLLOHOSP",
        "name": "Apollo Hospitals Enterprise",
        "sector": "Healthcare & Pharma",
        "category": "NIFTY 50",
        "reference_price": 6800.00,
        "description": "Largest healthcare chain in India operating hospitals and pharmacy network."
    },
    {
        "symbol": "DIVISLAB",
        "name": "Divi's Laboratories Ltd",
        "sector": "Healthcare & Pharma",
        "category": "NIFTY 50",
        "reference_price": 5200.00,
        "description": "Top tier producer of active pharmaceutical ingredients (APIs)."
    },

    # Infrastructure, Industrials & Defense
    {
        "symbol": "LT",
        "name": "Larsen & Toubro Ltd",
        "sector": "Infrastructure & Engineering",
        "category": "NIFTY 50",
        "reference_price": 3620.00,
        "description": "India's EPC infrastructure, high-tech manufacturing, and defense champion."
    },
    {
        "symbol": "ADANIENT",
        "name": "Adani Enterprises Ltd",
        "sector": "Infrastructure & Engineering",
        "category": "NIFTY 50",
        "reference_price": 2980.00,
        "description": "Flagship business incubator of Adani Group across airports, roads, and green energy."
    },
    {
        "symbol": "ADANIPORTS",
        "name": "Adani Ports & SEZ Ltd",
        "sector": "Infrastructure & Engineering",
        "category": "NIFTY 50",
        "reference_price": 1420.00,
        "description": "India's largest commercial ports operator and end-to-end logistics provider."
    },
    {
        "symbol": "ULTRACEMCO",
        "name": "UltraTech Cement Ltd",
        "sector": "Infrastructure & Engineering",
        "category": "NIFTY 50",
        "reference_price": 11200.00,
        "description": "Third largest cement manufacturer in the world outside of China."
    },
    {
        "symbol": "GRASIM",
        "name": "Grasim Industries Ltd",
        "sector": "Infrastructure & Engineering",
        "category": "NIFTY 50",
        "reference_price": 2600.00,
        "description": "Aditya Birla flagship in viscose staple fiber, chemicals, and Birla Opus paints."
    },
    {
        "symbol": "BEL",
        "name": "Bharat Electronics Ltd",
        "sector": "Defense & Aerospace",
        "category": "NIFTY 50",
        "reference_price": 290.00,
        "description": "Premier aerospace and defense electronics manufacturer for Indian Armed Forces."
    },
    {
        "symbol": "HAL",
        "name": "Hindustan Aeronautics Ltd",
        "sector": "Defense & Aerospace",
        "category": "NIFTY Next 50",
        "reference_price": 4500.00,
        "description": "State-owned aerospace and defense company building fighter aircraft and helicopters."
    },

    # Telecom
    {
        "symbol": "BHARTIARTL",
        "name": "Bharti Airtel Ltd",
        "sector": "Telecommunications",
        "category": "NIFTY 50",
        "reference_price": 1650.00,
        "description": "Top 3 mobile service provider globally across India, South Asia, and Africa."
    },
]

COMPANIES_BY_SYMBOL: Dict[str, Dict] = {c["symbol"]: c for c in COMPANIES_DATA}
ALL_SYMBOLS: List[str] = [c["symbol"] for c in COMPANIES_DATA]


def get_all_companies() -> List[Dict]:
    """Retrieve full catalog of trading companies."""
    return COMPANIES_DATA


def get_company(symbol: str) -> Optional[Dict]:
    """Look up company metadata by ticker symbol."""
    return COMPANIES_BY_SYMBOL.get(symbol.strip().upper())


def get_reference_price(symbol: str) -> float:
    """Return fallback reference price for symbol or 500.0 if unlisted."""
    comp = get_company(symbol)
    if comp:
        return comp["reference_price"]
    return 500.0
